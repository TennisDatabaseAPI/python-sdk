"""One season of a tournament, round by round. Needs a paid plan.

Run: TENNIS_API_KEY=... python examples/tournament_draw.py tn_1d50xrzv 2026
"""

import sys

from tennisdatabaseapi import Client, UpgradeRequiredError

tournament_id, season = (sys.argv[1], int(sys.argv[2])) if len(sys.argv) > 2 else ("tn_1d50xrzv", 2026)
with Client() as tennis:
    try:
        draw = tennis.tournaments.draw(tournament_id, season)
    except UpgradeRequiredError as e:
        sys.exit(str(e))
    print(f"{draw['tournament']['name']} {draw['season']}")
    if draw["champion"]:
        print(f"Won by {draw['champion']['name']}")
    for r in draw["rounds"]:
        print(f"\n{(r['round'] or 'round not known').replace('_', ' ')}: {len(r['matches'])} matches")
        for m in r["matches"][:4]:
            print(f"  {m['winner']['name']} beat {m['loser']['name']}  {m['score']}")
