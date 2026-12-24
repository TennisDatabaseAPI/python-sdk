"""Live tennis scores, printed as they change. Needs a plan with live scores.

Run: TENNIS_API_KEY=... python examples/live_scores_async.py
"""

import asyncio

from tennisdatabaseapi import AsyncClient


async def main() -> None:
    seen = {}
    async with AsyncClient() as tennis:
        while True:
            page = await tennis.matches.live()
            async for m in page.items():
                if seen.get(m["id"]) != m["score"]:
                    seen[m["id"]] = m["score"]
                    print(m["tournament"]["name"], m["player_1"], m["player_2"], m["score"])
            await asyncio.sleep(15)          # the scores are read every 15 seconds


try:
    asyncio.run(main())
except KeyboardInterrupt:
    pass
