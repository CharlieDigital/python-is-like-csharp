# Demonstrates: streaming an async generator out as JSON Lines with Pydantic
# Guide: docs/pages/advanced/generators-yield.md#streaming-json-lines
# Run:   uv run python src/python/scripts/advanced/generators_yield/json_lines_stream.py

import asyncio
from collections.abc import AsyncGenerator

from pydantic import BaseModel, TypeAdapter


class CalendarEvent(BaseModel):
    id: str
    source: str


async def get_events() -> AsyncGenerator[CalendarEvent]:
    for source in ["gcal", "o365"]:
        for n in (1, 2):
            await asyncio.sleep(0)  # Stand-in for an API call
            yield CalendarEvent(id=f"{source}-{n}", source=source)


async def json_lines() -> AsyncGenerator[bytes]:
    adapter = TypeAdapter(CalendarEvent)

    async for evt in get_events():
        # One top-level JSON value per line; no big array in memory
        yield adapter.dump_json(evt) + b"\n"


async def main() -> None:
    async for line in json_lines():
        print(line.decode(), end="")


asyncio.run(main())
