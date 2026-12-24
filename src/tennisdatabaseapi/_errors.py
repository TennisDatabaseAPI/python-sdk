"""Every exception this package raises extends :class:`TennisAPIError`, so one ``except`` covers them all."""

from __future__ import annotations

from typing import Any, Mapping, Optional

import httpx

__all__ = [
    "TennisAPIError",
    "ConnectionError",
    "APIError",
    "AuthenticationError",
    "UpgradeRequiredError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "QuotaExceededError",
    "ServerError",
]


class TennisAPIError(Exception):
    """The base of every error this package raises."""


class ConnectionError(TennisAPIError):  # noqa: A001 - our own, under tennisdatabaseapi
    """No answer came back: DNS, TLS, a dropped connection or the timeout. Retried before it is raised."""


class APIError(TennisAPIError):
    """The API answered with an error: a machine ``code``, a ``message`` written for people, and a link to ``docs``."""

    def __init__(self, message: str, *, status: int, code: str, error: Mapping[str, Any],
                 response: Optional[httpx.Response] = None) -> None:
        super().__init__(message)
        self.message = message
        self.status = status
        self.code = code
        self.error = dict(error)
        self.docs: Optional[str] = self.error.get("docs")
        self.response = response

    def __repr__(self) -> str:
        return f"{type(self).__name__}(status={self.status}, code={self.code!r})"


class AuthenticationError(APIError):
    """401: no key, or one the API does not recognise. Get a free key at https://tennisdatabaseapi.com/documentation/quick-start."""


class UpgradeRequiredError(APIError):
    """403 ``upgrade_required``: the endpoint, or the dates asked for, are on a bigger plan than the key's."""

    @property
    def plan_needed(self) -> Any:
        """The key of the plan that opens it: ``live``, ``archive`` or ``complete``."""
        return self.error.get("plan_needed")


class NotFoundError(APIError):
    """404: no player, match, tournament or pair with that id, or no such endpoint."""


class ValidationError(APIError):
    """400 or 422: a parameter is missing, malformed or not one the endpoint takes. The message names it."""


class RateLimitError(APIError):
    """429 ``rate_limited``: too many calls this minute. Retried after ``Retry-After``, then raised."""

    @property
    def retry_after(self) -> Optional[float]:
        """Seconds until a call will be answered again."""
        v = self.response.headers.get("retry-after") if self.response is not None else None
        try:
            return float(v) if v is not None else None
        except ValueError:
            return None


class QuotaExceededError(RateLimitError):
    """429 ``quota_exceeded``: the day's calls (free key) or month's calls are spent. Never retried."""


class ServerError(APIError):
    """5xx: something went wrong on the API's side. Retried before it is raised."""


def error_from_response(r: httpx.Response) -> APIError:
    """Maps an error answer to the most specific exception."""
    try:
        body = r.json()
    except ValueError:
        body = None
    found = body.get("error") if isinstance(body, dict) else None
    err: Mapping[str, Any] = found if isinstance(found, dict) else {}
    s = r.status_code
    code = str(err.get("code") or f"http_{s}")
    message = str(err.get("message") or f"The API answered HTTP {s}.")
    cls: type[APIError] = APIError
    if s == 401:
        cls = AuthenticationError
    elif s == 403:
        cls = UpgradeRequiredError
    elif s == 404:
        cls = NotFoundError
    elif s in (400, 422):
        cls = ValidationError
    elif s == 429:
        cls = QuotaExceededError if code == "quota_exceeded" else RateLimitError
    elif s >= 500:
        cls = ServerError
    return cls(message, status=s, code=code, error=err, response=r)
