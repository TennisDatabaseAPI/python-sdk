"""Every endpoint in the API's own specification can be reached, with every parameter it takes and none it does not."""

from __future__ import annotations

import inspect
import json
import re
from pathlib import Path
from typing import Any, Iterator

import pytest

import tennisdatabaseapi

SPEC = {(e["method"], e["path"]): e for e in json.loads((Path(__file__).parent / "endpoints.json").read_text(encoding="utf-8"))}
RESOURCES = ("matches", "players", "rankings", "tournaments", "doubles", "markets", "records", "database", "account")
# The API takes the page size under two names. The client uses the shorter one.
LEFT_OUT = {"per_page"}


def methods(client: Any) -> Iterator[tuple[str, Any]]:
    for r in RESOURCES:
        for name, fn in inspect.getmembers(getattr(client, r), inspect.ismethod):
            if not name.startswith("_"):
                yield f"{r}.{name}", fn


NAMES = [n for n, _ in methods(tennisdatabaseapi.Client("k"))]


@pytest.mark.parametrize("name", NAMES)
def test_a_method_sends_what_its_endpoint_takes(tennis, q, name):
    fn = dict(methods(tennis))[name]
    doc = re.match(r"``(GET) (/v1/[^`]+)``", inspect.getdoc(fn) or "")
    assert doc, f"{name} does not say which endpoint it calls"
    spec = SPEC[(doc.group(1), doc.group(2))]
    args: dict[str, Any] = {p: "x1" for p in inspect.signature(fn).parameters}
    q.page([])
    fn(**args)
    path = re.sub(r"\{\w+\}", "x1", spec["path"])
    assert (q.requests[0].method, q.path()) == (spec["method"], path)
    in_path = set(re.findall(r"\{(\w+)\}", spec["path"]))
    assert set(q.query()) == set(spec["params"]) - in_path - (LEFT_OUT if "limit" in spec["params"] else set())
    assert ("Free key" in (inspect.getdoc(fn) or "")) == spec["free"]


def test_every_endpoint_has_exactly_one_method(tennis):
    docs = [re.match(r"``(GET) (/v1/[^`]+)``", inspect.getdoc(f) or "") for _, f in methods(tennis)]
    assert sorted(m.groups() for m in docs if m) == sorted(SPEC)
