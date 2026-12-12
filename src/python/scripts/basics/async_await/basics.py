# Demonstrates: async def, await, and asyncio.run
# Guide: docs/pages/basics/async-await.md#basics
# Run:   uv run python src/python/scripts/basics/async_await/basics.py
import asyncio
from dataclasses import dataclass


@dataclass(frozen=True)
class Profile:
    name: str


async def get_profiles() -> list[Profile]:
    await asyncio.sleep(0.01)  # Pretend this is an HTTP call
    return [Profile("Ada Lovelace"), Profile("Alan Turing")]


async def fetch_profiles() -> list[Profile]:
    return await get_profiles()


async def main() -> None:
    # Calling an `async def` only creates a coroutine; nothing has run yet
    pending = fetch_profiles()
    print(type(pending).__name__)  # coroutine

    results = await pending
    print([p.name for p in results])


# The entry point of an async program (top-level `await` is not allowed)
asyncio.run(main())
