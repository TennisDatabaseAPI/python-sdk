"""Yesterday's tennis results, tournament by tournament. Works on the free key.

Run: TENNIS_API_KEY=... python examples/quickstart.py
"""

from tennisdatabaseapi import Client

with Client() as tennis:
    by_tournament = {}
    for m in tennis.matches.yesterday().items():
        by_tournament.setdefault(m["tournament"]["name"], []).append(m)
    for name, matches in by_tournament.items():
        print(name)
        for m in matches:
            print(f"  {m['winner']['name']:>24}  beat  {m['loser']['name']:<24} {m['score']}")
