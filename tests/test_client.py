from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import httpx
import pytest

import tennisdatabaseapi
from tennisdatabaseapi import (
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


def test_sends_the_key_as_a_bearer_token_and_never_in_the_address(tennis, q):
    q.page({})
    tennis.account.usage()
    r = q.requests[0]
    assert r.headers["Authorization"] == "Bearer key_test"
    assert str(r.url) == "https://api.tennisdatabaseapi.com/v1/usage"
    assert "key_test" not in repr(tennis)


def test_a_missing_key_is_refused_before_any_call(monkeypatch):
    monkeypatch.delenv("TENNIS_API_KEY", raising=False)
    for key in (None, "", "  "):
        with pytest.raises(TennisAPIError, match="free key"):
            tennisdatabaseapi.Client(key)


def test_the_key_can_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("TENNIS_API_KEY", " key_env ")
    assert tennisdatabaseapi.Client()._headers["Authorization"] == "Bearer key_env"


def test_values_are_sent_as_the_api_reads_them(tennis, q):
    q.page([])
    late = datetime(2026, 12, 21, 1, 0, tzinfo=timezone(timedelta(hours=7)))
    tennis.players.rankings("pl_1", date(2026, 12, 1), late, limit=10)
    assert q.query() == {"from": "2026-12-01", "to": "2026-12-20", "limit": "10"}
    q.page([])
    tennis.rankings.on_date(date(2015, 6, 1), "women", list="doubles")
    assert (q.path(), q.query()) == ("/v1/rankings/2015-06-01", {"tour": "women", "list": "doubles"})


def test_ids_are_escaped_and_required(tennis, q):
    q.page({})
    tennis.players.get("a/b c?")
    assert q.path() == "/v1/players/a%2Fb%20c%3F"
    with pytest.raises(ValueError, match="id is required"):
        tennis.players.get("")


def test_an_answer_behaves_like_its_data(tennis, q):
    q.json(200, {"data": {"name": "Zverev A.", "record": None}, "meta": {"held_back": "prices"}},
           {"x-ratelimit-limit": "10", "x-ratelimit-remaining": "9", "x-ratelimit-reset": "12", "x-quota-remaining": "49"})
    p = tennis.players.get("pl_f560sfd7")
    assert p["name"] == "Zverev A." and p.get("umpire", "-") == "-" and "name" in p
    assert p.rate_limit == tennisdatabaseapi.RateLimit(10, 9, 12, 49) == tennis.last_rate_limit
    assert p.held_back == "prices" and p.to_dict()["meta"] == {"held_back": "prices"}
    assert list(p.items()) == []


def test_an_empty_meta_comes_as_a_list_and_is_read_as_nothing(tennis, q):
    q.json(200, {"data": {"id": "mt_1"}, "meta": []})
    m = tennis.matches.get("mt_1")
    assert m.meta == {} and not m.has_more and m.held_back is None
    assert m.rate_limit == tennisdatabaseapi.RateLimit(None, None, None, None)


def test_items_walk_every_page_with_the_same_filters(tennis, q):
    q.page([1, 2], next_cursor="c_2")
    q.page([3], next_cursor=None)
    assert list(tennis.matches.yesterday(tour="men").items()) == [1, 2, 3]
    assert q.query() == {"tour": "men", "cursor": "c_2"}


def test_a_page_number_is_dropped_once_a_cursor_takes_over(tennis, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(tennis.players.search("sinner", page=3).items()) == [1, 2]
    assert q.query() == {"search": "sinner", "cursor": "c_2"}


def test_a_path_keeps_its_ids_on_the_next_page(tennis, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(tennis.players.head_to_head("pl_1", "pl_2").items()) == [1, 2]
    assert (q.path(), q.query()) == ("/v1/h2h/pl_1/pl_2", {"cursor": "c_2"})


def test_items_stop_at_max_without_fetching_more(tennis, q):
    q.page([1, 2, 3], next_cursor="c_2")
    assert list(tennis.matches.yesterday().items(max=3)) == [1, 2, 3]
    assert list(tennisdatabaseapi.Response([1], {}, httpx.Response(200)).items(max=0)) == []
    assert len(q.requests) == 1


@pytest.mark.parametrize("call,rows", [
    (lambda t: t.players.rankings("pl_1"), "weeks"),
    (lambda t: t.players.elo("pl_1"), "before_each_match"),
    (lambda t: t.doubles.pair("dp_1"), "matches"),
])
def test_items_find_the_rows_beside_other_details(tennis, q, call, rows):
    q.page({"player": {"id": "pl_1"}, rows: [1]}, next_cursor="c_2")
    q.page({"player": {"id": "pl_1"}, rows: [2]})
    assert list(call(tennis).items()) == [1, 2]


def test_a_count_named_matches_is_not_taken_for_rows(tennis, q):
    q.page({"matches": 89, "stats": {}})
    assert list(tennis.players.statistics("pl_1", 2026, "clay").items()) == []


def test_a_cursor_that_never_moves_cannot_loop_for_ever(tennis, q):
    for _ in range(3):
        q.page([], next_cursor="c_same")
    assert list(tennis.matches.live().items()) == []
    assert len(q.requests) == 2


@pytest.mark.parametrize("status,code,cls", [
    (400, "bad_request", ValidationError),
    (401, "unauthorized", AuthenticationError),
    (403, "upgrade_required", UpgradeRequiredError),
    (404, "not_found", NotFoundError),
    (405, "wrong_method", APIError),
    (422, "unknown_parameter", ValidationError),
    (429, "quota_exceeded", QuotaExceededError),
])
def test_errors_become_exceptions_at_once(tennis, q, slept, status, code, cls):
    q.error(status, code, {"retry-after": "5"}, plan_needed="complete")
    with pytest.raises(cls) as e:
        tennis.matches.get("mt_1")
    assert (type(e.value), e.value.status, e.value.code) == (cls, status, code)
    assert str(e.value) == "Said plainly." and e.value.docs.endswith("/errors")
    if isinstance(e.value, UpgradeRequiredError):
        assert e.value.plan_needed == "complete"
    assert slept == [] and len(q.requests) == 1


def test_an_error_page_that_is_not_json_is_still_an_error(tennis, q):
    q.answers = [httpx.Response(502, text="<html>") for _ in range(3)]
    with pytest.raises(ServerError):
        tennis.account.usage()
    q.answers = [httpx.Response(200, text="<html>")]
    with pytest.raises(APIError) as e:
        tennis.account.usage()
    assert e.value.code == "bad_response"


def test_the_minutes_limit_waits_as_long_as_the_api_says(tennis, q, slept):
    q.error(429, "rate_limited", {"retry-after": "7"})
    q.page([])
    tennis.matches.yesterday()
    assert slept == [7.0]


def test_a_wait_longer_than_allowed_is_raised_not_slept(tennis, q, slept):
    q.error(429, "rate_limited", {"retry-after": "3600"})
    with pytest.raises(RateLimitError) as e:
        tennis.matches.yesterday()
    assert e.value.retry_after == 3600 and slept == []


def test_server_errors_and_lost_connections_are_retried_then_raised(tennis, q, slept):
    q.error(503, "server_error")
    q.answers.append(httpx.ConnectError("reset"))
    q.page([5])
    assert tennis.matches.yesterday().data == [5] and len(slept) == 2
    q.answers = [httpx.ConnectError("down")] * 3
    with pytest.raises(ConnectionError):
        tennis.matches.yesterday()


def test_any_path_can_be_asked_for_directly(tennis, q):
    q.page({})
    tennis.get("v1/players/{id}/matches", {"id": "pl_1", "season": 2026})
    assert (q.path(), q.query()) == ("/v1/players/pl_1/matches", {"season": "2026"})
