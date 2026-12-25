# Changelog

All notable changes to `tennisdatabaseapi` are listed here. Versions follow [Semantic Versioning](https://semver.org).

## 1.1.0

- Five new calls: what is new in live matches, running statistics of a match in play, a player's statistics by season, the statistics of two players' meetings, and the matches changed since a time.
- Matches over a range of dates, and a player's matches and statistics by surface, round, opponent, result and more.

## 1.0.0

The first release, with 41 endpoints of the [Tennis Database API](https://tennisdatabaseapi.com).

- `Client` and `AsyncClient`, with the same resources and calls.
- `items()` and `pages()` follow every page.
- Retries for the minute's limit, server errors and lost connections. A spent quota is never retried.
- One exception for each kind of error, with the API's code, message and a link to its documentation.
- Fully typed. One dependency, httpx.
