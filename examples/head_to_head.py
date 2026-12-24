"""Two players' record against each other. Needs a paid plan.

Run: TENNIS_API_KEY=... python examples/head_to_head.py zverev shelton
"""

import sys

from tennisdatabaseapi import Client, UpgradeRequiredError


def find(tennis: Client, name: str) -> dict:
    found = list(tennis.players.search(name))
    if not found:
        sys.exit(f"No player found for {name}")
    # Several players share a surname: take the one ranked highest now.
    return min(found, key=lambda p: (p["ranking"] or {}).get("current") or 99999)


names = sys.argv[1:3] if len(sys.argv) > 2 else ["zverev", "shelton"]
with Client() as tennis:
    a, b = (find(tennis, n) for n in names)
    try:
        meetings = tennis.players.head_to_head(a["id"], b["id"])
    except UpgradeRequiredError as e:
        sys.exit(str(e))
    wins = meetings.meta["wins"]
    print(a['name'], wins.get(a['id'], 0), '-', wins.get(b['id'], 0), b['name'], '\n')
    for m in meetings.items():
        print(f"{m['date']}  {m['tournament']['name']:<24} {m['winner']['name']} {m['score']}")
