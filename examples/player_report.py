"""A player's record by season, titles, and serve and return figures. The figures need a paid plan.

Run: TENNIS_API_KEY=... python examples/player_report.py pl_f560sfd7
"""

import sys

from tennisdatabaseapi import Client, UpgradeRequiredError

player_id = sys.argv[1] if len(sys.argv) > 1 else "pl_f560sfd7"
with Client() as tennis:
    p = tennis.players.get(player_id)
    print(f"{p['full_name']}, {p['country']}. Won {p['record']['all']['won']}, lost {p['record']['all']['lost']}.\n")
    for s in tennis.players.seasons(player_id)["seasons"][:5]:
        print(f"{s['season']}  won {s['won']:>3}  lost {s['lost']:>3}")
    titles = tennis.players.titles(player_id)
    print(f"\n{titles['titles']} titles: " + ", ".join(f"{n} {level}" for level, n in titles["by_level"].items()))
    try:
        figures = tennis.players.statistics(player_id)
    except UpgradeRequiredError as e:
        sys.exit(f"\n{e}")
    print(f"\nOver {figures['matches']} matches")
    for name, f in figures["stats"].items():
        mine, theirs = (f"{x['pct']}%" if "pct" in x else x["per_match"] for x in (f["player"], f["opponents"]))
        print(f"  {name.replace('_', ' '):<28} {mine!s:>8}   opponents {theirs!s:>8}")
