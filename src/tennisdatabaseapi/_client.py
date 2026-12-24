"""The clients: :class:`Client` (blocking) and :class:`AsyncClient` (asyncio). Both reach every endpoint the same way."""

from __future__ import annotations

import asyncio
import os
import platform
import random
import re
import time
from datetime import date, datetime, timezone
from typing import Any, Awaitable, Mapping, Optional
from urllib.parse import quote

import httpx

from . import _resources as res
from ._errors import (
    QuotaExceededError,
    APIError,
    ConnectionError,
    TennisAPIError,
    RateLimitError,
    ServerError,
    error_from_response,
)
from ._response import AsyncResponse, RateLimit, Response
from ._version import __version__

__all__ = ["Client", "AsyncClient", "BASE_URL"]

BASE_URL = "https://api.tennisdatabaseapi.com"
_PATH_PARAM = re.compile(r"\{(\w+)\}")


def _text(v: Any) -> str:
    """One value as the API reads it: booleans as true or false, dates as YYYY-MM-DD in UTC."""
    if isinstance(v, datetime):
        return (v.astimezone(timezone.utc) if v.tzinfo else v).date().isoformat()
    if isinstance(v, date):
        return v.isoformat()
    if isinstance(v, bool):
        return "true" if v else "false"
    return str(v)


class _Base:
    """What both clients share: the key, the address, the parameters and the retry rules."""

    def __init__(self, api_key: Optional[str], *, base_url: str, timeout: float, max_retries: int,
                 max_retry_delay: float) -> None:
        key = (api_key if api_key is not None else os.environ.get("TENNIS_API_KEY") or "").strip()
        if not key:
            raise TennisAPIError("No API key: pass it to Client(\"...\"), or set TENNIS_API_KEY. "
                                "Get a free key at https://tennisdatabaseapi.com/documentation/quick-start")
        self._headers = {
            "Authorization": f"Bearer {key}",
            "Accept": "application/json",
            "User-Agent": f"tennisdatabaseapi-python/{__version__} python/{platform.python_version()}",
        }
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max(0, max_retries)
        self.max_retry_delay = max_retry_delay
        self.last_rate_limit: Optional[RateLimit] = None
        """The limits the last answer reported, or ``None`` before the first call."""

    def __repr__(self) -> str:
        return f"<{type(self).__name__} {self.base_url}>"

    def build_url(self, path: str, params: Optional[Mapping[str, Any]] = None) -> tuple[str, dict[str, str]]:
        """The address and query for a path. Names in braces are filled from ``params``; ``None`` is never sent."""
        left = dict(params or {})

        def fill(m: "re.Match[str]") -> str:
            v = left.pop(m.group(1), None)
            if v is None or v == "":
                raise ValueError(f"{m.group(1)} is required for this call.")
            return quote(_text(v), safe="")

        filled = _PATH_PARAM.sub(fill, path if path.startswith("/") else "/" + path)
        return self.base_url + filled, {k: _text(v) for k, v in left.items() if v is not None}

    def _wait(self, attempt: int, retry_after: Optional[str]) -> Optional[float]:
        """Seconds to wait before the next try, or ``None`` when the API asks for longer than is allowed."""
        if retry_after is not None:
            try:
                asked = max(0.0, float(retry_after))
                return asked if asked <= self.max_retry_delay else None
            except ValueError:
                pass
        return float(min(self.max_retry_delay, 0.5 * (2 ** attempt) * (1 + random.random() / 4)))

    def _retry_in(self, e: TennisAPIError, attempt: int) -> Optional[float]:
        """Retried: the minute's rate limit (the call was refused before it ran), a server error and a lost
        connection. Never: a spent quota, a bad request, a missing key or plan."""
        if attempt >= self.max_retries:
            return None
        if isinstance(e, RateLimitError):
            if isinstance(e, QuotaExceededError):
                return None
        elif not isinstance(e, (ServerError, ConnectionError)):
            return None
        r = e.response if isinstance(e, APIError) else None
        return self._wait(attempt, r.headers.get("retry-after") if r is not None else None)

    def _read(self, r: httpx.Response) -> httpx.Response:
        self.last_rate_limit = RateLimit.from_headers(r.headers)
        if r.status_code >= 400:
            raise error_from_response(r)
        return r

    @staticmethod
    def _body(r: httpx.Response) -> tuple[Any, dict[str, Any]]:
        try:
            body = r.json()
        except ValueError:
            body = None
        if not isinstance(body, dict) or "data" not in body:
            raise APIError(f"The API sent an answer this client could not read (HTTP {r.status_code}).", status=r.status_code,
                           code="bad_response", error={}, response=r)
        meta = body.get("meta")
        return body["data"], meta if isinstance(meta, dict) else {}


class Client(_Base):
    """The Tennis Database API client.

    >>> tennis = Client("...")                 # or set TENNIS_API_KEY
    >>> for match in tennis.matches.yesterday().items():
    ...     print(match["winner"]["name"], "beat", match["loser"]["name"])

    Every endpoint hangs off one of the resources below, and :meth:`get` reaches any path directly. Use it in a
    ``with`` block, or call :meth:`close`, to free the connection.
    """

    def __init__(self, api_key: Optional[str] = None, *, base_url: str = BASE_URL, timeout: float = 30.0,
                 max_retries: int = 2, max_retry_delay: float = 60.0, http_client: Optional[httpx.Client] = None) -> None:
        super().__init__(api_key, base_url=base_url, timeout=timeout, max_retries=max_retries, max_retry_delay=max_retry_delay)
        self._http = http_client or httpx.Client()
        self._own_http = http_client is None
        self._sleep = time.sleep

        self.matches = res.Matches[Response](self)
        self.players = res.Players[Response](self)
        self.rankings = res.Rankings[Response](self)
        self.tournaments = res.Tournaments[Response](self)
        self.doubles = res.Doubles[Response](self)
        self.markets = res.Markets[Response](self)
        self.records = res.Records[Response](self)
        self.database = res.Database[Response](self)
        self.account = res.Account[Response](self)

    def __enter__(self) -> "Client":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def close(self) -> None:
        if self._own_http:
            self._http.close()

    def get(self, path: str, params: Optional[Mapping[str, Any]] = None) -> Response:
        """Any GET path, with its query: ``tennis.get("/v1/players/{id}", {"id": "pl_f560sfd7"})``."""
        url, query = self.build_url(path, params)
        attempt = 0
        while True:
            try:
                try:
                    r = self._read(self._http.get(url, params=query, headers=self._headers,
                                              timeout=self.timeout, follow_redirects=False))
                    break
                except httpx.TransportError as e:
                    raise ConnectionError(f"Could not reach the Tennis Database API: {e}") from e
            except TennisAPIError as e:
                wait = self._retry_in(e, attempt)
                if wait is None:
                    raise
            self._sleep(wait)
            attempt += 1

        def following(cursor: str) -> Response:
            again = {k: v for k, v in (params or {}).items() if k != "page"}
            return self.get(path, {**again, "cursor": cursor})

        return Response(*self._body(r), r, following)


class AsyncClient(_Base):
    """The Tennis Database API client for asyncio: the same resources and calls as :class:`Client`, awaited.

    >>> async with AsyncClient("...") as tennis:
    ...     page = await tennis.matches.yesterday()
    ...     async for match in page.items():
    ...         print(match["winner"]["name"])
    """

    def __init__(self, api_key: Optional[str] = None, *, base_url: str = BASE_URL, timeout: float = 30.0,
                 max_retries: int = 2, max_retry_delay: float = 60.0,
                 http_client: Optional[httpx.AsyncClient] = None) -> None:
        super().__init__(api_key, base_url=base_url, timeout=timeout, max_retries=max_retries, max_retry_delay=max_retry_delay)
        self._http = http_client or httpx.AsyncClient()
        self._own_http = http_client is None
        self._sleep = asyncio.sleep

        self.matches = res.Matches[Awaitable[AsyncResponse]](self)
        self.players = res.Players[Awaitable[AsyncResponse]](self)
        self.rankings = res.Rankings[Awaitable[AsyncResponse]](self)
        self.tournaments = res.Tournaments[Awaitable[AsyncResponse]](self)
        self.doubles = res.Doubles[Awaitable[AsyncResponse]](self)
        self.markets = res.Markets[Awaitable[AsyncResponse]](self)
        self.records = res.Records[Awaitable[AsyncResponse]](self)
        self.database = res.Database[Awaitable[AsyncResponse]](self)
        self.account = res.Account[Awaitable[AsyncResponse]](self)

    async def __aenter__(self) -> "AsyncClient":
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        if self._own_http:
            await self._http.aclose()

    async def get(self, path: str, params: Optional[Mapping[str, Any]] = None) -> AsyncResponse:
        """Any GET path, with its query."""
        url, query = self.build_url(path, params)
        attempt = 0
        while True:
            try:
                try:
                    r = self._read(await self._http.get(url, params=query, headers=self._headers,
                                                    timeout=self.timeout, follow_redirects=False))
                    break
                except httpx.TransportError as e:
                    raise ConnectionError(f"Could not reach the Tennis Database API: {e}") from e
            except TennisAPIError as e:
                wait = self._retry_in(e, attempt)
                if wait is None:
                    raise
            await self._sleep(wait)
            attempt += 1

        async def following(cursor: str) -> AsyncResponse:
            again = {k: v for k, v in (params or {}).items() if k != "page"}
            return await self.get(path, {**again, "cursor": cursor})

        return AsyncResponse(*self._body(r), r, following)
