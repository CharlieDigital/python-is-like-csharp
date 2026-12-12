# Demonstrates: how TaskGroup cancels siblings and raises an ExceptionGroup
# Guide: docs/pages/basics/async-await.md#concurrency
# Run:   uv run python src/python/scripts/basics/async_await/task_group_errors.py
import asyncio


async def fails() -> None:
    await asyncio.sleep(0.01)
    raise ValueError("chat service is down")


async def slow() -> None:
    try:
        await asyncio.sleep(10)
    except asyncio.CancelledError:
        print("slow() was cancelled")
        raise


async def main() -> None:
    try:
        async with asyncio.TaskGroup() as group:
            group.create_task(fails())
            group.create_task(slow())
    except* ValueError as group_error:
        print("caught:", group_error.exceptions[0])


asyncio.run(main())
