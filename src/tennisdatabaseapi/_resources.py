"""Every endpoint, grouped as resources. Each is written once and serves both clients: on
:class:`~tennisdatabaseapi.Client` a call returns a :class:`~tennisdatabaseapi.Response`, on
:class:`~tennisdatabaseapi.AsyncClient` an awaitable :class:`~tennisdatabaseapi.AsyncResponse`.

"Free key" in a description means a free key opens it, for the days it reads. Everything else needs a paid plan:
https://tennisdatabaseapi.com/pricing

``tour`` is ``men`` or ``women``. ``tier`` is ``slam``, ``tour``, ``challenger``, ``itf``, ``utr``, ``team`` or ``other``.
A page holds up to 50 rows, which ``limit`` makes smaller.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Generic, Optional, TypeVar, Union

R = TypeVar("R")

Day = Union[str, date]
"""``YYYY-MM-DD``, or a date."""


class _Resource(Generic[R]):
    def __init__(self, client: Any) -> None:
        self._c = client

    def _get(self, path: str, /, **params: Any) -> R:
        # "from" is a word Python keeps for itself, so the methods say date_from and date_to.
        named = {{"date_from": "from", "date_to": "to"}.get(k, k): v for k, v in params.items()}
        return self._c.get(path, named)  # type: ignore[no-any-return]


class Matches(_Resource[R]):
    """Results, fixtures, live scores and everything held about one match."""

    def on_day(self, date: Optional[Day] = None, *, tour: Optional[str] = None, tier: Optional[str] = None,
               tournament: Optional[str] = None, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
               has_points: Optional[bool] = None, has_statistics: Optional[bool] = None, limit: Optional[int] = None,
               page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/matches``: every singles match of a day, with scores and closing prices. ``date`` can also be
        ``today`` or ``yesterday``, and is today when left out.
        ``date_from`` and ``date_to`` read a range instead, up to 366 days. Free key."""
        return self._get("/v1/matches", date=date, tour=tour, tier=tier, tournament=tournament, date_from=date_from,
                         date_to=date_to, has_points=has_points, has_statistics=has_statistics, limit=limit,
                         page=page, cursor=cursor)

    def yesterday(self, *, tour: Optional[str] = None, tier: Optional[str] = None, limit: Optional[int] = None,
                  page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/results/yesterday``: yesterday's results. Free key."""
        return self._get("/v1/results/yesterday", tour=tour, tier=tier, limit=limit, page=page, cursor=cursor)

    def fixtures(self, *, tour: Optional[str] = None, tier: Optional[str] = None, tournament: Optional[str] = None,
                 player: Optional[str] = None, include: Optional[str] = None, limit: Optional[int] = None,
                 page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/fixtures``: matches under way and up to two days ahead, with start time, rankings and Elo.
        ``include`` is ``bookmakers``, ``markets`` or both with a comma between. Free key."""
        return self._get("/v1/fixtures", tour=tour, tier=tier, tournament=tournament, player=player, include=include,
                         limit=limit, page=page, cursor=cursor)

    def live(self, *, tour: Optional[str] = None, tier: Optional[str] = None, tournament: Optional[str] = None,
             status: Optional[str] = None, player: Optional[str] = None, match_id: Optional[str] = None,
             limit: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/live``: singles matches in play, read every 15 seconds, and those just finished. ``status`` is
        ``live`` or ``finished``."""
        return self._get("/v1/live", tour=tour, tier=tier, tournament=tournament, status=status, player=player,
                         match_id=match_id, limit=limit, page=page, cursor=cursor)

    def live_match(self, live_id: str) -> R:
        """``GET /v1/live/{id}``: one match in play, point by point. ``live_id`` is the ``lv_`` id from ``live()``."""
        return self._get("/v1/live/{id}", id=live_id)

    def live_statistics(self, live_id: str, period: Optional[str] = None) -> R:
        """``GET /v1/live/{id}/statistics``: running serve and return figures of a match in play. ``period`` is
        ``match``, ``set_1`` to ``set_5`` or ``current_set``."""
        return self._get("/v1/live/{id}/statistics", id=live_id, period=period)

    def live_changes(self, since: Optional[str] = None, *, match: Optional[str] = None, player: Optional[str] = None,
                     tour: Optional[str] = None, tier: Optional[str] = None, per_page: Optional[int] = None) -> R:
        """``GET /v1/live/changes``: only what is new in live matches: each point, game and set. Pass the last
        answer's ``meta["next_cursor"]`` as ``since`` to get what came after it."""
        return self._get("/v1/live/changes", since=since, match=match, player=player, tour=tour, tier=tier,
                         per_page=per_page)

    def get(self, match_id: str) -> R:
        """``GET /v1/matches/{id}``: one match in full, with statistics, prices, court, weather and every point. Free key."""
        return self._get("/v1/matches/{id}", id=match_id)

    def statistics(self, match_id: str) -> R:
        """``GET /v1/matches/{id}/statistics``: serve and return figures for the match and each set. Free key."""
        return self._get("/v1/matches/{id}/statistics", id=match_id)

    def points(self, match_id: str) -> R:
        """``GET /v1/matches/{id}/points``: every game and point, with who served and who broke. Free key."""
        return self._get("/v1/matches/{id}/points", id=match_id)

    def prices(self, match_id: str) -> R:
        """``GET /v1/matches/{id}/odds``: closing and opening prices, and the games, sets and score markets. Free key."""
        return self._get("/v1/matches/{id}/odds", id=match_id)

    def price_moves(self, match_id: str) -> R:
        """``GET /v1/matches/{id}/moves``: each change of the match price before the start, timed. Free key."""
        return self._get("/v1/matches/{id}/moves", id=match_id)


class Players(_Resource[R]):
    """Players: search, profiles, results, statistics, titles, rankings and head to head."""

    def search(self, search: str, *, tour: Optional[str] = None, limit: Optional[int] = None, page: Optional[int] = None,
               cursor: Optional[str] = None) -> R:
        """``GET /v1/players``: find players by at least 3 letters of a name. Free key."""
        return self._get("/v1/players", search=search, tour=tour, limit=limit, page=page, cursor=cursor)

    def get(self, player_id: str) -> R:
        """``GET /v1/players/{id}``: a player's profile, with wins and losses by surface. Free key."""
        return self._get("/v1/players/{id}", id=player_id)

    def matches(self, player_id: str, season: Optional[int] = None, *, date_from: Optional[Day] = None,
                date_to: Optional[Day] = None, surface: Optional[str] = None, tier: Optional[str] = None,
                round: Optional[str] = None, opponent: Optional[str] = None, opponent_rank_max: Optional[int] = None,
                result: Optional[str] = None, status: Optional[str] = None, has_points: Optional[bool] = None,
                has_statistics: Optional[bool] = None, limit: Optional[int] = None, page: Optional[int] = None,
                cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{id}/matches``: a player's matches, newest first. ``result`` is ``won`` or ``lost``, and
        ``opponent_rank_max=10`` keeps to opponents ranked in the top ten that day."""
        return self._get("/v1/players/{id}/matches", id=player_id, season=season, date_from=date_from,
                         date_to=date_to, surface=surface, tier=tier, round=round, opponent=opponent,
                         opponent_rank_max=opponent_rank_max, result=result, status=status, has_points=has_points,
                         has_statistics=has_statistics, limit=limit, page=page, cursor=cursor)

    def seasons(self, player_id: str) -> R:
        """``GET /v1/players/{id}/seasons``: won and lost by season, and by surface within each. Free key."""
        return self._get("/v1/players/{id}/seasons", id=player_id)

    def statistics(self, player_id: str, season: Optional[int] = None, surface: Optional[str] = None, *,
                   date_from: Optional[Day] = None, date_to: Optional[Day] = None, tier: Optional[str] = None,
                   round: Optional[str] = None, opponent: Optional[str] = None,  # noqa: A002
                   opponent_rank_max: Optional[int] = None, result: Optional[str] = None,
                   status: Optional[str] = None, before_match: Optional[str] = None,
                   last_n: Optional[int] = None) -> R:
        """``GET /v1/players/{id}/statistics``: serve and return figures over many matches, beside those of the opponents.
        ``surface`` is ``hard``, ``clay``, ``grass`` or ``carpet``. ``last_n`` keeps to the latest matches, and
        ``before_match`` to those completed before one started."""
        return self._get("/v1/players/{id}/statistics", id=player_id, season=season, surface=surface,
                         date_from=date_from, date_to=date_to, tier=tier, round=round, opponent=opponent,
                         opponent_rank_max=opponent_rank_max, result=result, status=status, before_match=before_match,
                         last_n=last_n)

    def season_statistics(self, player_id: str, from_season: Optional[int] = None, to_season: Optional[int] = None, *,
                          surface: Optional[str] = None) -> R:
        """``GET /v1/players/{id}/statistics/seasons``: serve and return figures season by season, beside those of
        the opponents."""
        return self._get("/v1/players/{id}/statistics/seasons", id=player_id, from_season=from_season,
                         to_season=to_season, surface=surface)

    def titles(self, player_id: str, tier: Optional[str] = None) -> R:
        """``GET /v1/players/{id}/titles``: every final won and lost, by level. Free key."""
        return self._get("/v1/players/{id}/titles", id=player_id, tier=tier)

    def rankings(self, player_id: str, date_from: Optional[Day] = None, date_to: Optional[Day] = None, *,
                 limit: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{id}/rankings``: ranking and points week by week, newest first. ``items()`` walks the weeks."""
        return self._get("/v1/players/{id}/rankings", id=player_id, date_from=date_from, date_to=date_to, limit=limit,
                         page=page, cursor=cursor)

    def elo(self, player_id: str, *, limit: Optional[int] = None, page: Optional[int] = None,
            cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{id}/elo``: the Elo rating now, and before every match. ``items()`` walks the matches."""
        return self._get("/v1/players/{id}/elo", id=player_id, limit=limit, page=page, cursor=cursor)

    def head_to_head(self, player_id: str, opponent_id: str, *, limit: Optional[int] = None, page: Optional[int] = None,
                     cursor: Optional[str] = None) -> R:
        """``GET /v1/h2h/{a}/{b}``: every meeting of two players. ``meta["wins"]`` has the count for each."""
        return self._get("/v1/h2h/{a}/{b}", a=player_id, b=opponent_id, limit=limit, page=page, cursor=cursor)

    def head_to_head_statistics(self, player_id: str, opponent_id: str, *, surface: Optional[str] = None,
                                season: Optional[int] = None, tier: Optional[str] = None) -> R:
        """``GET /v1/h2h/{a}/{b}/statistics``: two players' serve and return figures added up over their matches
        against each other."""
        return self._get("/v1/h2h/{a}/{b}/statistics", a=player_id, b=opponent_id, surface=surface, season=season,
                         tier=tier)


class Rankings(_Resource[R]):
    """The ranking lists, now and on any date, and Elo."""

    def current(self, tour: Optional[str] = None, *, limit: Optional[int] = None, page: Optional[int] = None,
                cursor: Optional[str] = None) -> R:
        """``GET /v1/rankings``: the singles rankings now, with each player's highest ranking and Elo. Free key."""
        return self._get("/v1/rankings", tour=tour, limit=limit, page=page, cursor=cursor)

    def on_date(self, date: Day, tour: Optional[str] = None, *, list: Optional[str] = None,  # noqa: A002 - the API's name
                limit: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/rankings/{date}``: the list of the week of a date, men from 1973 and women from 2003. ``list`` is
        ``singles`` or, for women, ``doubles``."""
        return self._get("/v1/rankings/{date}", date=date, tour=tour, list=list, limit=limit, page=page, cursor=cursor)

    def elo(self, tour: Optional[str] = None, surface: Optional[str] = None, *, limit: Optional[int] = None,
            page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/elo``: the players Elo rates highest, overall or on one surface. ``surface`` is ``all``, ``hard``,
        ``clay`` or ``grass``. Free key."""
        return self._get("/v1/elo", tour=tour, surface=surface, limit=limit, page=page, cursor=cursor)


class Tournaments(_Resource[R]):
    """Tournaments, their seasons, draws and champions, and the week's calendar."""

    def search(self, search: Optional[str] = None, *, tour: Optional[str] = None, tier: Optional[str] = None,
               limit: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/tournaments``: tournaments by name, tour or tier. Free key."""
        return self._get("/v1/tournaments", search=search, tour=tour, tier=tier, limit=limit, page=page, cursor=cursor)

    def get(self, tournament_id: str) -> R:
        """``GET /v1/tournaments/{id}``: a tournament and every season held. Free key."""
        return self._get("/v1/tournaments/{id}", id=tournament_id)

    def champions(self, tournament_id: str) -> R:
        """``GET /v1/tournaments/{id}/champions``: the final of every season, and who has won it most. Free key."""
        return self._get("/v1/tournaments/{id}/champions", id=tournament_id)

    def season(self, tournament_id: str, season: int, *, has_points: Optional[bool] = None,
               has_statistics: Optional[bool] = None, limit: Optional[int] = None, page: Optional[int] = None,
               cursor: Optional[str] = None) -> R:
        """``GET /v1/tournaments/{id}/{season}``: every match of one season."""
        return self._get("/v1/tournaments/{id}/{season}", id=tournament_id, season=season, has_points=has_points,
                         has_statistics=has_statistics, limit=limit, page=page, cursor=cursor)

    def draw(self, tournament_id: str, season: int) -> R:
        """``GET /v1/tournaments/{id}/{season}/draw``: one season round by round, with seeds and entry."""
        return self._get("/v1/tournaments/{id}/{season}/draw", id=tournament_id, season=season)

    def calendar(self, date: Optional[Day] = None, *, tour: Optional[str] = None, tier: Optional[str] = None,
                 season: Optional[int] = None, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
                 surface: Optional[str] = None, limit: Optional[int] = None, page: Optional[int] = None,
                 cursor: Optional[str] = None) -> R:
        """``GET /v1/calendar``: the events played in the week of a date, this week when left out.
        ``season``, or ``date_from`` and ``date_to``, read further. Free key."""
        return self._get("/v1/calendar", date=date, tour=tour, tier=tier, season=season, date_from=date_from,
                         date_to=date_to, surface=surface, limit=limit, page=page, cursor=cursor)


class Doubles(_Resource[R]):
    """Doubles matches and pairs."""

    def on_day(self, date: Optional[Day] = None, *, tour: Optional[str] = None, tier: Optional[str] = None,
               limit: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/doubles``: every doubles match of a day, yesterday when left out, with both pairs and the score."""
        return self._get("/v1/doubles", date=date, tour=tour, tier=tier, limit=limit, page=page, cursor=cursor)

    def statistics(self, match_id: str) -> R:
        """``GET /v1/doubles/matches/{id}/statistics``: each pair's serve and return figures, where the match has them."""
        return self._get("/v1/doubles/matches/{id}/statistics", id=match_id)

    def points(self, match_id: str) -> R:
        """``GET /v1/doubles/matches/{id}/points``: every game and point, where the match has them."""
        return self._get("/v1/doubles/matches/{id}/points", id=match_id)

    def pair(self, pair_id: str, *, limit: Optional[int] = None, page: Optional[int] = None,
             cursor: Optional[str] = None) -> R:
        """``GET /v1/doubles/pairs/{id}``: a pair's record together. ``items()`` walks their matches, newest first."""
        return self._get("/v1/doubles/pairs/{id}", id=pair_id, limit=limit, page=page, cursor=cursor)


class Markets(_Resource[R]):
    """What closing prices have said about results, counted over the whole archive."""

    def accuracy(self) -> R:
        """``GET /v1/markets/accuracy``: how often the closing favourite won, by price, level, surface and season. Free key."""
        return self._get("/v1/markets/accuracy")

    def upsets(self) -> R:
        """``GET /v1/markets/upsets``: the biggest upsets at Grand Slam and tour level, by closing price. Free key."""
        return self._get("/v1/markets/upsets")

    def margins(self) -> R:
        """``GET /v1/markets/margins``: each bookmaker's average margin since the start of last year."""
        return self._get("/v1/markets/margins")


class Records(_Resource[R]):
    """Who has won most."""

    def all_time(self, tour: Optional[str] = None) -> R:
        """``GET /v1/records``: the most matches won and the most titles, all time. Free key."""
        return self._get("/v1/records", tour=tour)

    def season(self, season: int, tour: Optional[str] = None) -> R:
        """``GET /v1/records/{season}``: the most matches won and the most titles in one season. Free key."""
        return self._get("/v1/records/{season}", season=season, tour=tour)


class Database(_Resource[R]):
    """What is held, how current it is, and one search over it all."""

    def search(self, q: str) -> R:
        """``GET /v1/search``: players and tournaments together, by at least 2 letters of a name. Free key."""
        return self._get("/v1/search", q=q)

    def coverage(self, *, season: Optional[int] = None, tour: Optional[str] = None, tier: Optional[str] = None) -> R:
        """``GET /v1/meta/coverage``: what is held, season by season. Free key."""
        return self._get("/v1/meta/coverage", season=season, tour=tour, tier=tier)

    def freshness(self) -> R:
        """``GET /v1/freshness``: the newest day held of each kind of data. Not counted as a call. Free key."""
        return self._get("/v1/freshness")

    def changes(self, since: Optional[Union[str, date, datetime]] = None, *, dataset: Optional[str] = None,
                tour: Optional[str] = None, per_page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/changes``: which matches were added, corrected or removed since a time in UTC, the last 24 hours
        when left out. ``dataset`` is ``matches``, ``points``, ``statistics`` or ``odds``."""
        return self._get("/v1/changes", since=since, dataset=dataset, tour=tour, per_page=per_page, cursor=cursor)


class Account(_Resource[R]):
    """Your key."""

    def usage(self) -> R:
        """``GET /v1/usage``: your plan, calls used, limits and the dates it reads. Not counted as a call. Free key."""
        return self._get("/v1/usage")
