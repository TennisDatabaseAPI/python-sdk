"""The official Python client for the Tennis Database API (https://tennisdatabaseapi.com).

Tennis results since 1877, live scores, fixtures, rankings, Elo, match statistics, point by point, draws and closing prices,
for the men's and women's game.

>>> from tennisdatabaseapi import Client
>>> tennis = Client("...")
>>> for match in tennis.matches.yesterday().items():
...     print(match["winner"]["name"], "beat", match["loser"]["name"], match["score"])
"""

from ._client import BASE_URL, AsyncClient, Client
from ._errors import (
    APIError,
    AuthenticationError,
    ConnectionError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    TennisAPIError,
    UpgradeRequiredError,
    ValidationError,
)
from ._response import AsyncResponse, RateLimit, Response
from ._version import __version__

__all__ = [
    "Client",
    "AsyncClient",
    "Response",
    "AsyncResponse",
    "RateLimit",
    "BASE_URL",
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
    "__version__",
]
