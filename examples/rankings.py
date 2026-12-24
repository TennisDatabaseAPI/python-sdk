"""The top of the singles rankings, with Elo beside it. Works on the free key.

Run: TENNIS_API_KEY=... python examples/rankings.py women
"""

import sys

from tennisdatabaseapi import Client

tour = sys.argv[1] if len(sys.argv) > 1 else "men"
with Client() as tennis:
    table = tennis.rankings.current(tour, limit=20)
    print(f"{tour}, {table.meta['as_of']}\n")
    for row in table:
        print(f"{row['rank']:>3}  {row['player']['name']:<24} {row['player']['country'] or '':<16} highest {row['highest']}, Elo {row['elo']}")
