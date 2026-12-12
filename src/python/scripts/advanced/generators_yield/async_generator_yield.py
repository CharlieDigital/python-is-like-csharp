# Demonstrates: async generators merging two sources into one stream
# Guide: docs/pages/advanced/generators-yield.md#example
# Run:   uv run python src/python/scripts/advanced/generators_yield/async_generator_yield.py  # noqa: E501

import asyncio
from collections.abc import AsyncGenerator


# An API call that produces a set of events
async def get_gcal_events() -> list[str]:
    return ["gcal-1", "gcal-2"]


# An API call that produces a set of events
async def get_o365_events() -> list[str]:
    return ["o365-1", "o365-2"]


# Async generator function that virtualizes both sets as one stream
async def get_events() -> AsyncGenerator[str]:
    gcal_events = await get_gcal_events()
    for evt in gcal_events:
        yield evt  # 👈 Yield

    o365_events = await get_o365_events()
    for evt in o365_events:
        yield evt  # 👈 Yield


async def main() -> None:
    # It looks like a single stream 👇
    async for evt in get_events():
        print(evt)


asyncio.run(main())
