# Demonstrates: bounded producer/consumer with asyncio.Queue and anyio memory streams
# Guide: docs/pages/advanced/channels.md#basics-producer-and-consumer
# Run:   uv run python src/python/scripts/advanced/channels/basic_channel.py

import asyncio

import anyio
from anyio.streams.memory import MemoryObjectReceiveStream, MemoryObjectSendStream

JOBS = ["resize-1", "resize-2", "resize-3"]


async def queue_example() -> None:
    # 1. Create a bounded queue (capacity 2)
    queue = asyncio.Queue[str](maxsize=2)

    # 2. Producer: put jobs, then signal done
    async def produce() -> None:
        for job in JOBS:
            await queue.put(job)  # Waits here when the queue is full
            print(f"Queued: {job}")
        queue.shutdown()  # Python 3.13+: the closest thing to `Complete()`

    # 3. Consumer: drain until the queue is shut down and empty
    async def consume() -> None:
        try:
            while True:
                job = await queue.get()
                await asyncio.sleep(0.05)
                print(f"Processed: {job}")
        except asyncio.QueueShutDown:
            pass

    # 4. Run both concurrently
    async with asyncio.TaskGroup() as group:
        group.create_task(produce())
        group.create_task(consume())


async def stream_example() -> None:
    # 1. Create a bounded, typed stream pair (capacity 2)
    send, receive = anyio.create_memory_object_stream[str](max_buffer_size=2)

    # 2. Producer: send jobs; leaving `async with` closes the send side
    async def produce(sender: MemoryObjectSendStream[str]) -> None:
        async with sender:
            for job in JOBS:
                await sender.send(job)
                print(f"Queued: {job}")

    # 3. Consumer: `async for` ends when the send side closes
    async def consume(receiver: MemoryObjectReceiveStream[str]) -> None:
        async with receiver:
            async for job in receiver:
                await anyio.sleep(0.05)
                print(f"Processed: {job}")

    # 4. Run both concurrently
    async with anyio.create_task_group() as group:
        group.start_soon(produce, send)
        group.start_soon(consume, receive)


async def main() -> None:
    print("asyncio.Queue")
    await queue_example()
    print("anyio memory object stream")
    await stream_example()


anyio.run(main)
