# Demonstrates: asyncio.to_thread for blocking calls and a process pool for CPU work
# Guide: docs/pages/basics/async-await.md#concurrency-and-parallelism
# Run:   uv run python src/python/scripts/basics/async_await/threads_and_processes.py
import asyncio
import time
from concurrent.futures import ProcessPoolExecutor


def blocking_read() -> str:
    time.sleep(0.1)  # A blocking library call (requests, a sync DB driver)
    return "file contents"


def crunch(n: int) -> int:
    return sum(i * i for i in range(n))


async def main() -> None:
    # ❌ Calling blocking_read() directly would freeze the event loop
    # ✅ Hand it to a worker thread instead
    text = await asyncio.to_thread(blocking_read)
    print(text)

    # CPU-bound work: the GIL means threads will not help, so use processes
    loop = asyncio.get_running_loop()
    with ProcessPoolExecutor(max_workers=2) as pool:
        results = await asyncio.gather(
            loop.run_in_executor(pool, crunch, 100_000),
            loop.run_in_executor(pool, crunch, 200_000),
        )
    print(results)


if __name__ == "__main__":
    asyncio.run(main())
