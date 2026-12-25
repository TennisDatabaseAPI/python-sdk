# Tennis Database API: Python client

The official Python client for the [Tennis Database API](https://tennisdatabaseapi.com): tennis results back to 1877 for men and women, live scores, fixtures, rankings, Elo, serve and return statistics, point by point, draws, head to head and closing prices.

[Website](https://tennisdatabaseapi.com) · [Documentation](https://tennisdatabaseapi.com/documentation) · [Get a free key](https://tennisdatabaseapi.com/documentation/quick-start) · [Plans](https://tennisdatabaseapi.com/pricing) · [Support](https://tennisdatabaseapi.com/support)

```python
from tennisdatabaseapi import Client

tennis = Client("your key")

for match in tennis.matches.yesterday().items():
    print(match["winner"]["name"], "beat", match["loser"]["name"], match["score"], "at", match["tournament"]["name"])
```

That runs on the free key.

## Contents

- [What the data covers](#what-the-data-covers)
- [Install](#install)
- [Quick start](#quick-start)
- [What the free key opens](#what-the-free-key-opens)
- [Recipes](#recipes): [find a player](#find-a-player) · [head to head](#head-to-head) · [serve and return statistics](#serve-and-return-statistics) · [rankings and Elo](#rankings-and-elo) · [a Grand Slam draw](#a-grand-slam-draw) · [fixtures and live scores](#fixtures-and-live-scores) · [point by point](#point-by-point) · [pandas](#results-into-pandas)
- [Every endpoint](#every-endpoint)
- [Paging](#paging)
- [Async](#async)
- [Errors](#errors)
- [Limits and retries](#limits-and-retries)
- [Settings](#settings)
- [Questions](#questions)

## What the data covers

| | |
|---|---|
| **Results** | More than 2.3 million matches from 1877 to today, from Grand Slams and tour events to challengers and ITF tournaments, singles and doubles |
| **Statistics** | Aces, double faults, first serve, break points, points won on serve and return and more, for the match and each set |
| **Point by point** | Every game in order, with who served, breaks, break points and set points |
| **Players** | Profiles, records by season and surface, titles, and head to head |
| **Rankings** | The lists now and by week, men from 1973 and women from 2003, and an Elo rating before every match |
| **Tournaments** | Every season held, with its matches, draw and champions |
| **Closing prices** | The market's closing and opening prices for matches already played, and how often the favourite won |
| **Now** | Fixtures up to two days ahead, and live scores read every 15 seconds |

Older and lower-level matches have fewer details than recent tour matches. The [coverage page](https://tennisdatabaseapi.com/coverage) counts what is held, season by season.

## Install

```bash
pip install tennisdatabaseapi
```

Python 3.9 or newer. The only dependency is [httpx](https://www.python-httpx.org).

## Quick start

1. Get a [free key](https://tennisdatabaseapi.com/documentation/quick-start). No card is needed.
2. Set it as `TENNIS_API_KEY`, or pass it to `Client("your key")`.
3. Ask for something:

```python
from tennisdatabaseapi import Client

with Client() as tennis:
    for m in tennis.matches.on_day("yesterday", tour="women").items():
        print(m["tournament"]["name"], m["round"], m["winner"]["name"], m["score"])
```

An answer behaves like the data inside it, and also tells you about the call:

```python
player = tennis.players.get("pl_f560sfd7")
player["full_name"]                         # "Zverev Alexander"
player.data                                 # the plain dict
player.meta                                 # paging, and notes on the answer
player.held_back                            # what your plan left out, if anything
player.rate_limit.quota_remaining           # calls left
```

There are more ready-to-run scripts in [`examples/`](examples).

## What the free key opens

26 of the 46 endpoints here, marked **Free** in [the table below](#every-endpoint), at 10 calls a minute and 50 a day. Matches on it run from yesterday to two days ahead. Rankings, Elo, player profiles, titles and champions are open too.

A call your plan does not reach raises `UpgradeRequiredError` and says which plan opens it. A single field your plan does not include is still there, as `None`, and `held_back` says so.

## Recipes

### Find a player

```python
for p in tennis.players.search("zverev", tour="men"):
    print(p["id"], p["full_name"], p["country"], p["ranking"])
```

Every list and match gives the same `id`, so you only look it up once.

### Head to head

```python
meetings = tennis.players.head_to_head("pl_f560sfd7", "pl_3vde2gfg")
print(meetings.meta["wins"])                                    # {"pl_f560sfd7": 7, "pl_3vde2gfg": 0}
for m in meetings.items():
    print(m["date"], m["tournament"]["name"], m["winner"]["name"], m["score"])
```

### Serve and return statistics

```python
# one match, or one set of it
stats = tennis.matches.statistics("mt_9e5aq213")["stats"]
print(stats["match"]["aces"]["winner"], stats["match"]["aces"]["loser"])
print(stats["set_1"]["break_points_won"])

# a player's season on one surface, beside their opponents
clay = tennis.players.statistics("pl_f560sfd7", season=2026, surface="clay")
print(clay["stats"]["service_games_won"]["player"]["pct"])
print(clay["stats"]["service_games_won"]["opponents"]["pct"])

# season by season, and against one opponent
for s in tennis.players.season_statistics("pl_f560sfd7", 2024)["seasons"]:
    print(s["season"], s["matches_played"], "matches,", s["stats"]["aces"]["player"]["per_match"], "aces a match")
both = tennis.players.head_to_head_statistics("pl_f560sfd7", "pl_3vde2gfg")
print(both["matches_played"], "meetings,", both["stats"]["aces"]["player_a"]["total"], "aces to", both["stats"]["aces"]["player_b"]["total"])
```

### Rankings and Elo

```python
for row in tennis.rankings.current("women", limit=10):
    print(row["rank"], row["player"]["name"], row["elo"])

tennis.rankings.on_date("2015-06-01", "men")                    # the list of that week
tennis.rankings.elo("women", surface="clay")                    # the best on clay

for week in tennis.players.rankings("pl_f560sfd7", date_from="2026-01-01").items():
    print(week["week"], week["rank"], week["points"])
```

### A Grand Slam draw

```python
draw = tennis.tournaments.draw("tn_1d50xrzv", 2026)             # the men's US Open
for r in draw["rounds"]:
    print(r["round"], len(r["matches"]))

for final in tennis.tournaments.champions("tn_1d50xrzv")["champions"][:10]:
    print(final["season"], final["champion"]["name"], final["score"])
```

`tennis.tournaments.search("wimbledon")` finds the ids. The men's and women's events have one each.

### Fixtures and live scores

```python
for f in tennis.matches.fixtures(tier="tour").items():
    print(f["start_time"], f["player_1"]["player"]["name"], "v", f["player_2"]["player"]["name"])

for m in tennis.matches.live().items():
    print(m["id"], m["score"], m["age_seconds"], "seconds old")

news = tennis.matches.live_changes(tour="men")                  # the last 15 minutes
later = tennis.matches.live_changes(news.meta["next_cursor"], tour="men")   # and only what came after
```

### Point by point

```python
for g in tennis.matches.points("mt_9e5aq213")["games"]:
    print(g["set"], g["game"], "served by the", g["server"], "break" if g["break"] else "", g["points"])
```

### Results into pandas

```python
import pandas as pd

rows = tennis.players.matches("pl_f560sfd7", season=2026).items()
df = pd.json_normalize(list(rows))
df.groupby("tournament.surface")["id"].count()
```

## Every endpoint

Each endpoint links to its own page in the documentation, with every parameter. **Paid** is any paid plan, **Live** a plan with live scores.

### Matches, results and live scores

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `matches.on_day()` | [`GET /v1/matches`](https://tennisdatabaseapi.com/documentation/endpoints/matches) | Every singles match of a day, with scores and closing prices | Free |
| `matches.yesterday()` | [`GET /v1/results/yesterday`](https://tennisdatabaseapi.com/documentation/endpoints/results-yesterday) | Yesterday's results | Free |
| `matches.fixtures()` | [`GET /v1/fixtures`](https://tennisdatabaseapi.com/documentation/endpoints/fixtures) | Matches under way and up to two days ahead, with start time, rankings and Elo | Free |
| `matches.live()` | [`GET /v1/live`](https://tennisdatabaseapi.com/documentation/endpoints/live) | Singles matches in play, read every 15 seconds, and those just finished | Live |
| `matches.live_match()` | [`GET /v1/live/{id}`](https://tennisdatabaseapi.com/documentation/endpoints/live-match) | One match in play, point by point | Live |
| `matches.live_statistics()` | [`GET /v1/live/{id}/statistics`](https://tennisdatabaseapi.com/documentation/endpoints/live-statistics) | Running serve and return figures of a match in play | Live |
| `matches.live_changes()` | [`GET /v1/live/changes`](https://tennisdatabaseapi.com/documentation/endpoints/live-changes) | Only what is new in live matches since the last call: each point, game and set | Live |
| `matches.get()` | [`GET /v1/matches/{id}`](https://tennisdatabaseapi.com/documentation/endpoints/match) | One match in full, with statistics, prices, court, weather and every point | Free |
| `matches.statistics()` | [`GET /v1/matches/{id}/statistics`](https://tennisdatabaseapi.com/documentation/endpoints/match-statistics) | Serve and return figures for the match and each set | Free |
| `matches.points()` | [`GET /v1/matches/{id}/points`](https://tennisdatabaseapi.com/documentation/endpoints/match-points) | Every game and point, with who served and who broke | Free |
| `matches.prices()` | [`GET /v1/matches/{id}/odds`](https://tennisdatabaseapi.com/documentation/endpoints/match-odds) | Closing and opening prices, and the games, sets and score markets | Free |
| `matches.price_moves()` | [`GET /v1/matches/{id}/moves`](https://tennisdatabaseapi.com/documentation/endpoints/match-moves) | Each change of the match price before the start, timed | Free |

### Players

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `players.search()` | [`GET /v1/players`](https://tennisdatabaseapi.com/documentation/endpoints/players) | Find players by at least 3 letters of a name | Free |
| `players.get()` | [`GET /v1/players/{id}`](https://tennisdatabaseapi.com/documentation/endpoints/player) | A player's profile, with wins and losses by surface | Free |
| `players.matches()` | [`GET /v1/players/{id}/matches`](https://tennisdatabaseapi.com/documentation/endpoints/player-matches) | A player's matches, newest first | Paid |
| `players.seasons()` | [`GET /v1/players/{id}/seasons`](https://tennisdatabaseapi.com/documentation/endpoints/player-seasons) | Won and lost by season, and by surface within each | Free |
| `players.statistics()` | [`GET /v1/players/{id}/statistics`](https://tennisdatabaseapi.com/documentation/endpoints/player-statistics) | Serve and return figures over many matches, beside those of the opponents | Paid |
| `players.season_statistics()` | [`GET /v1/players/{id}/statistics/seasons`](https://tennisdatabaseapi.com/documentation/endpoints/player-statistics-seasons) | Serve and return figures season by season, beside those of the opponents | Paid |
| `players.titles()` | [`GET /v1/players/{id}/titles`](https://tennisdatabaseapi.com/documentation/endpoints/player-titles) | Every final won and lost, by level | Free |
| `players.rankings()` | [`GET /v1/players/{id}/rankings`](https://tennisdatabaseapi.com/documentation/endpoints/player-rankings) | Ranking and points week by week, newest first | Paid |
| `players.elo()` | [`GET /v1/players/{id}/elo`](https://tennisdatabaseapi.com/documentation/endpoints/player-elo) | The Elo rating now, and before every match | Paid |
| `players.head_to_head()` | [`GET /v1/h2h/{a}/{b}`](https://tennisdatabaseapi.com/documentation/endpoints/h2h) | Every meeting of two players | Paid |
| `players.head_to_head_statistics()` | [`GET /v1/h2h/{a}/{b}/statistics`](https://tennisdatabaseapi.com/documentation/endpoints/h2h-statistics) | Two players' serve and return figures over their matches against each other | Paid |

### Rankings and Elo

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `rankings.current()` | [`GET /v1/rankings`](https://tennisdatabaseapi.com/documentation/endpoints/rankings) | The singles rankings now, with each player's highest ranking and Elo | Free |
| `rankings.on_date()` | [`GET /v1/rankings/{date}`](https://tennisdatabaseapi.com/documentation/endpoints/rankings-date) | The list of the week of a date, men from 1973 and women from 2003 | Paid |
| `rankings.elo()` | [`GET /v1/elo`](https://tennisdatabaseapi.com/documentation/endpoints/elo) | The players Elo rates highest, overall or on one surface | Free |

### Tournaments

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `tournaments.search()` | [`GET /v1/tournaments`](https://tennisdatabaseapi.com/documentation/endpoints/tournaments) | Tournaments by name, tour or tier | Free |
| `tournaments.get()` | [`GET /v1/tournaments/{id}`](https://tennisdatabaseapi.com/documentation/endpoints/tournament) | A tournament and every season held | Free |
| `tournaments.champions()` | [`GET /v1/tournaments/{id}/champions`](https://tennisdatabaseapi.com/documentation/endpoints/tournament-champions) | The final of every season, and who has won it most | Free |
| `tournaments.season()` | [`GET /v1/tournaments/{id}/{season}`](https://tennisdatabaseapi.com/documentation/endpoints/tournament-season) | Every match of one season | Paid |
| `tournaments.draw()` | [`GET /v1/tournaments/{id}/{season}/draw`](https://tennisdatabaseapi.com/documentation/endpoints/tournament-draw) | One season round by round, with seeds and entry | Paid |
| `tournaments.calendar()` | [`GET /v1/calendar`](https://tennisdatabaseapi.com/documentation/endpoints/calendar) | The events played in the week of a date, this week when left out | Free |

### Doubles

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `doubles.on_day()` | [`GET /v1/doubles`](https://tennisdatabaseapi.com/documentation/endpoints/doubles) | Every doubles match of a day, yesterday when left out, with both pairs and the score | Paid |
| `doubles.statistics()` | [`GET /v1/doubles/matches/{id}/statistics`](https://tennisdatabaseapi.com/documentation/endpoints/doubles-statistics) | Each pair's serve and return figures, where the match has them | Paid |
| `doubles.points()` | [`GET /v1/doubles/matches/{id}/points`](https://tennisdatabaseapi.com/documentation/endpoints/doubles-points) | Every game and point, where the match has them | Paid |
| `doubles.pair()` | [`GET /v1/doubles/pairs/{id}`](https://tennisdatabaseapi.com/documentation/endpoints/doubles-pair) | A pair's record together | Paid |

### Closing prices

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `markets.accuracy()` | [`GET /v1/markets/accuracy`](https://tennisdatabaseapi.com/documentation/endpoints/markets-accuracy) | How often the closing favourite won, by price, level, surface and season | Free |
| `markets.upsets()` | [`GET /v1/markets/upsets`](https://tennisdatabaseapi.com/documentation/endpoints/markets-upsets) | The biggest upsets at Grand Slam and tour level, by closing price | Free |
| `markets.margins()` | [`GET /v1/markets/margins`](https://tennisdatabaseapi.com/documentation/endpoints/markets-margins) | Each bookmaker's average margin since the start of last year | Paid |

### Records

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `records.all_time()` | [`GET /v1/records`](https://tennisdatabaseapi.com/documentation/endpoints/records) | The most matches won and the most titles, all time | Free |
| `records.season()` | [`GET /v1/records/{season}`](https://tennisdatabaseapi.com/documentation/endpoints/records-season) | The most matches won and the most titles in one season | Free |

### Search and coverage

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `database.search()` | [`GET /v1/search`](https://tennisdatabaseapi.com/documentation/endpoints/search) | Players and tournaments together, by at least 2 letters of a name | Free |
| `database.coverage()` | [`GET /v1/meta/coverage`](https://tennisdatabaseapi.com/documentation/endpoints/coverage) | What is held, season by season | Free |
| `database.freshness()` | [`GET /v1/freshness`](https://tennisdatabaseapi.com/documentation/endpoints/freshness) | The newest day held of each kind of data | Free |
| `database.changes()` | [`GET /v1/changes`](https://tennisdatabaseapi.com/documentation/endpoints/changes) | Which matches were added, corrected or removed since a time | Paid |

### Your key

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `account.usage()` | [`GET /v1/usage`](https://tennisdatabaseapi.com/documentation/endpoints/usage) | Your plan, calls used, limits and the dates it reads | Free |

## Paging

Lists come a page at a time, up to 50 rows each. `items()` walks all of them, fetching as it goes:

```python
for m in tennis.players.matches("pl_f560sfd7").items():         # every match
    ...
for m in tennis.players.matches("pl_f560sfd7").items(max=100):  # the last 100
    ...
for page in tennis.rankings.current("men").pages():
    ...
```

Each page is one call.

## Async

`AsyncClient` has the same resources and calls:

```python
import asyncio
from tennisdatabaseapi import AsyncClient

async def main():
    async with AsyncClient() as tennis:
        a, b = await asyncio.gather(tennis.players.get("pl_f560sfd7"), tennis.players.get("pl_3vde2gfg"))
        print(a["name"], b["name"])
        page = await tennis.matches.yesterday()
        async for m in page.items():
            print(m["winner"]["name"], m["score"])

asyncio.run(main())
```

## Errors

Every error extends `TennisAPIError`. Those the API sends also carry `status`, `code` and `docs`, a link that explains it.

| Exception | When |
|---|---|
| `AuthenticationError` | No key, or one the API does not know |
| `UpgradeRequiredError` | The endpoint or the dates are on a bigger plan, which `plan_needed` names |
| `NotFoundError` | No such player, match, tournament or pair |
| `ValidationError` | A parameter is missing, malformed or unknown; the message names it |
| `RateLimitError` | Too many calls this minute, and the retries ran out |
| `QuotaExceededError` | The day's or month's calls are spent |
| `ServerError` | Something went wrong on the API's side |
| `ConnectionError` | No answer came back |

```python
from tennisdatabaseapi import NotFoundError, UpgradeRequiredError

try:
    match = tennis.matches.get("mt_9e5aq213")
except NotFoundError:
    print("No such match")
except UpgradeRequiredError as e:
    print(e, e.plan_needed)
```

The API's own list is on the [errors page](https://tennisdatabaseapi.com/documentation/errors).

## Limits and retries

- Over the minute's limit, the client waits as long as the API asks, then tries again.
- Server errors and lost connections are tried twice more, with a growing wait.
- A spent quota, a bad request or a missing plan is raised at once.
- `tennis.last_rate_limit` holds the limits from the last answer, and `tennis.account.usage()` reads them in full without counting as a call.

The limits for each plan are on the [plans page](https://tennisdatabaseapi.com/pricing).

## Settings

```python
Client(
    api_key=None,          # or TENNIS_API_KEY
    timeout=30.0,          # seconds for one call
    max_retries=2,
    max_retry_delay=60.0,  # a longer wait is raised instead
    http_client=None,      # your own httpx.Client, for a proxy
)
```

Any path can also be asked for directly: `tennis.get("/v1/players/{id}/seasons", {"id": "pl_f560sfd7"})`.

## Questions

**Is there a free tennis API?** Yes. A [free key](https://tennisdatabaseapi.com/documentation/quick-start) reads yesterday's results, the next two days' fixtures, the rankings, player profiles and champions, with no card.

**Does it have live tennis scores?** Yes, on the plans with live scores, through `tennis.matches.live()`. Each match says how many seconds old its score is.

**Does it cover the men's and the women's game?** Both, from Grand Slams to ITF events. Most calls take `tour="men"` or `tour="women"`.

**How far back do results go?** To the first Wimbledon in 1877. Matches with full statistics run mostly from 1991 for men and from 2017 for women.

**Can an AI assistant use it?** Yes. The API has its own [MCP server](https://tennisdatabaseapi.com/documentation/mcp) for Claude and other assistants.

**Something is wrong or missing.** For the data or your account, use the [support page](https://tennisdatabaseapi.com/support). For this client, open an [issue](https://github.com/TennisDatabaseAPI/python-sdk/issues).

## Licence

The code is MIT licensed, see [LICENSE](LICENSE). The data is under the [API's terms](https://tennisdatabaseapi.com/terms).
