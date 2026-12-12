# Demonstrates: ExceptionGroup and except* (Python 3.11+)
# Guide: docs/pages/basics/error-handling.md#exception-groups
# Run:   uv run python src/python/scripts/basics/error_handling/exception_groups.py
import asyncio


async def fail(message: str) -> None:
    raise ValueError(message)


async def main() -> None:
    try:
        async with asyncio.TaskGroup() as group:
            group.create_task(fail("first"))
            group.create_task(fail("second"))
    except* ValueError as group_error:
        print(len(group_error.exceptions), "errors")


asyncio.run(main())
