# Demonstrates: asyncio.gather and asyncio.TaskGroup (Task.WhenAll)
# Guide: docs/pages/basics/async-await.md#concurrency
# Run:   uv run python src/python/scripts/basics/async_await/concurrency.py
import asyncio
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    name: str


@dataclass(frozen=True)
class Chat:
    title: str


async def fetch_users() -> list[User]:
    await asyncio.sleep(0.1)
    return [User("Ada"), User("Alan")]


async def fetch_chats() -> list[Chat]:
    await asyncio.sleep(0.1)
    return [Chat("Engines"), Chat("Codebreaking")]


async def main() -> None:
    started = time.perf_counter()

    # gather: results come back in order and unpack like a tuple
    users, chats = await asyncio.gather(fetch_users(), fetch_chats())
    print(len(users), len(chats))  # 2 2

    # TaskGroup: structured concurrency (the modern default)
    async with asyncio.TaskGroup() as group:
        users_task = group.create_task(fetch_users())
        chats_task = group.create_task(fetch_chats())

    print(users_task.result()[0].name, chats_task.result()[0].title)

    elapsed = time.perf_counter() - started
    # Four 0.1s calls ran as two overlapping pairs
    print("overlapped:", elapsed < 0.35)  # True


asyncio.run(main())
