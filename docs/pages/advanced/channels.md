# Channels

[`System.Threading.Channels`](https://learn.microsoft.com/en-us/dotnet/core/extensions/channels) is .NET's built-in, thread-safe producer-consumer pipe (if you've used Go channels, you'll feel right at home).  One or more producers push items into the `Writer` side, one or more consumers pull them from the `Reader` side with `await foreach`, and the channel handles all the thread synchronization and backpressure for you.

Python doesn't have a type called `Channel`, but it has two very close relatives:

- **[`asyncio.Queue`](https://docs.python.org/3/library/asyncio-queue.html)** is the built-in.  It's a bounded or unbounded async queue with `await put()` and `await get()`.  Python 3.13 added `Queue.shutdown()`, which is the missing piece that makes it behave like `Channel<T>` (more on that in a moment).
- **[`anyio.create_memory_object_stream`](https://anyio.readthedocs.io/en/stable/streams.html#memory-object-streams)** is the one I reach for in typed, structured-concurrency code.  It hands you a *pair* of typed objects, a send stream and a receive stream, which is a much closer fit to `ChannelWriter<T>` and `ChannelReader<T>`.  It works on `asyncio` and `trio`, and `anyio` is already a dependency of FastAPI, Starlette, and httpx.

::: info Other Python options
For threads (not coroutines), the standard library's `queue.Queue` is the classic choice.  Libraries like `aiostream` and `asyncstdlib` add operators on top of async iterators, and if you're in a reactive-style codebase, `reactivex` fills the RxJS/Rx.NET niche.  For a simple in-process pipeline, `asyncio.Queue` or an `anyio` stream is the cleanest, near-zero-dependency parallel to `Channel<T>`.
:::

## Basics: Producer and Consumer

Here is a bounded queue with a capacity of `2`.  Once two items are buffered, the producer pauses until the consumer drains one:

<CodeSplitter>
  <template #left>

```python{4,9,11,17,19}
import asyncio

# 1. Create a bounded queue (capacity 2)
queue = asyncio.Queue[str](maxsize=2)

# 2. Producer: put jobs, then signal done
async def produce() -> None:
    for job in ["job-1", "job-2", "job-3"]:
        await queue.put(job)
        print(f"Queued: {job}")
    queue.shutdown()  # Python 3.13+

# 3. Consumer: drain until shut down
async def consume() -> None:
    try:
        while True:
            job = await queue.get()
            print(f"Processed: {job}")
    except asyncio.QueueShutDown:
        pass

# 4. Run both concurrently
async def main() -> None:
    async with asyncio.TaskGroup() as group:
        group.create_task(produce())
        group.create_task(consume())

asyncio.run(main())
```

  </template>
  <template #right>

```csharp{4,10,13,18-19}
using System.Threading.Channels;

// 1. Create a bounded channel (capacity 2)
var channel = Channel.CreateBounded<string>(2);

// 2. Producer: write jobs, then signal done
async Task ProduceAsync() {
  string[] jobs = ["job-1", "job-2", "job-3"];
  foreach (var job in jobs) {
    await channel.Writer.WriteAsync(job);
    Console.WriteLine($"Queued: {job}");
  }
  channel.Writer.Complete();
}

// 3. Consumer: drain until Complete() is called
async Task ConsumeAsync() {
  var reader = channel.Reader.ReadAllAsync();
  await foreach (var job in reader) {
    Console.WriteLine($"Processed: {job}");
  }
}

// 4. Run both concurrently
await Task.WhenAll(
  ProduceAsync(), ConsumeAsync()
);
```

  </template>
</CodeSplitter>

The Python side works in the same spirit: the producer `await`s `put()` (and sits there when the queue is full), the consumer `await`s `get()`, and `TaskGroup` runs them side by side and cancels the other if one of them raises.

::: tip Python 3.13's `Queue.shutdown()`
Before 3.13, an `asyncio.Queue` had no way to say "I'm done", so everyone invented a sentinel (`await queue.put(None)`) and a type of `Queue[str | None]` that infects every consumer.  `shutdown()` is the real thing: items already in the queue still drain, and then `get()` raises `QueueShutDown`.  That's the same contract as `Writer.Complete()`.
:::

## Typed Send and Receive Streams

`asyncio.Queue` is a single object that everybody shares.  C# lets you pass out *only* a `ChannelWriter<T>` to producers and *only* a `ChannelReader<T>` to consumers, so the type system says who can do what.  An `anyio` memory object stream gives you the same split, and closing the send side ends the receive side's `async for` loop:

<CodeSplitter>
  <template #left>

```python{8,10,15-16,20-22}
import anyio
from anyio.streams.memory import (
    MemoryObjectReceiveStream as Rx,
    MemoryObjectSendStream as Tx,
)

async def produce(tx: Tx[str]) -> None:
    async with tx:  # 👈 Closes on exit
        for job in ["job-1", "job-2", "job-3"]:
            await tx.send(job)
            print(f"Queued: {job}")

async def consume(rx: Rx[str]) -> None:
    async with rx:
        # 👇 Ends when the send side closes
        async for job in rx:
            print(f"Processed: {job}")

async def main() -> None:
    tx, rx = anyio.create_memory_object_stream[
        str
    ](max_buffer_size=2)

    async with anyio.create_task_group() as tg:
        tg.start_soon(produce, tx)
        tg.start_soon(consume, rx)

anyio.run(main)
```

  </template>
  <template #right>

```csharp{3-5,11,14-16,22,25-26}
using System.Threading.Channels;

async Task ProduceAsync(
  ChannelWriter<string> tx
) {
  string[] jobs = ["job-1", "job-2", "job-3"];
  foreach (var job in jobs) {
    await tx.WriteAsync(job);
    Console.WriteLine($"Queued: {job}");
  }
  tx.Complete(); // 👈 Close
}

async Task ConsumeAsync(
  ChannelReader<string> rx
) {
  await foreach (var job in rx.ReadAllAsync()) {
    Console.WriteLine($"Processed: {job}");
  }
}

var ch = Channel.CreateBounded<string>(2);

await Task.WhenAll(
  ProduceAsync(ch.Writer),
  ConsumeAsync(ch.Reader)
);
```

  </template>
</CodeSplitter>

Notice how close the mental model is:

|Concept|Python (`asyncio.Queue`)|Python (`anyio` stream)|C# (`System.Threading.Channels`)|
|--|--|--|--|
|**Bounded queue**|`asyncio.Queue(maxsize=2)`|`create_memory_object_stream(max_buffer_size=2)`|`Channel.CreateBounded<T>(2)`|
|**Unbounded queue**|`asyncio.Queue()`|`create_memory_object_stream(math.inf)`|`Channel.CreateUnbounded<T>()`|
|**Push item**|`await queue.put(item)`|`await tx.send(item)`|`await channel.Writer.WriteAsync(item)`|
|**Signal done**|`queue.shutdown()`|`tx.close()` (or leave `async with tx`)|`channel.Writer.Complete()`|
|**Consume stream**|`while True: await queue.get()`|`async for x in rx`|`await foreach (var x in channel.Reader.ReadAllAsync())`|
|**Many producers**|Share the queue|`tx.clone()` per producer|Share the `Writer`|

::: warning `anyio` defaults to a buffer of zero
`create_memory_object_stream()` with no arguments creates a *rendezvous* stream: `send()` waits until a receiver is ready to take the item.  That's great for strict backpressure but surprising if you expected a queue.  `Channel.CreateBounded<T>(capacity)` requires a capacity of at least one, so you can't hit that by accident in C#.
:::

::: warning Concurrent vs parallel
`asyncio` and `anyio` run everything concurrently on a single-threaded event loop.  Neither `asyncio.Queue` nor a memory object stream is safe to touch from another thread (use `anyio.from_thread` or `queue.Queue` at that boundary).  In C#, `Channel<T>` is both concurrent ***and*** parallel: multiple producers can write from different threads at the same time while a single reader drains them safely with zero manual locks.

For I/O-bound pipelines (calling APIs, LLMs, databases) the single-threaded model is plenty.  For CPU-bound work in Python, hand it to a process pool; free-threaded builds exist but aren't the default.
:::

## Pairing Channels with Unions

One of my favorite backend patterns is pairing channels with [unions](../basics/unions-and-closed-hierarchies.md).

Say you're processing incoming call logs and need to run three independent, slow tasks for each call (for example, three parallel LLM or API calls): score **urgency**, pick a **routing** team, and extract **keywords**.  Running those serially wastes time; running them in parallel and mutating shared state invites race conditions.

With a channel and a union, all three producers run concurrently and push different result types into ***one*** typed stream, while a single consumer aggregates them without any locks.

In Python, a union is a type alias (`A | B | C`), and `match` with `assert_never` gives you the exhaustiveness check that the C# `switch` has built in:

<CodeSplitter>
  <template #left>

```python{19,23-25,36-37,41,57-59}
import math
from dataclasses import dataclass
from typing import assert_never
import anyio

# 1. Union of independent facets (no tags)
@dataclass
class Urgency:
    level: str

@dataclass
class Routing:
    team: str

@dataclass
class Keywords:
    tags: list[str]

type CallFacet = Urgency | Routing | Keywords
type Msg = tuple[int, CallFacet]

# 2. Single stream carrying (id, facet)
tx, rx = anyio.create_memory_object_stream[
    Msg
](math.inf)

# 3. Single consumer, exhaustive match
def summarize(facet: CallFacet) -> str:
    match facet:
        case Urgency(level=level):
            return f"urgency={level}"
        case Routing(team=team):
            return f"team={team}"
        case Keywords(tags=tags):
            return f"tags={len(tags)}"
        case _ as never:
            assert_never(never)

async def consume() -> None:
    async with rx:
        async for call_id, facet in rx:
            msg = summarize(facet)
            print(f"Call #{call_id}: {msg}")

# 4. Fan out sends, then close the stream
FACETS: list[CallFacet] = [
    Urgency("High"),
    Routing("Billing"),
    Keywords(["vip"]),
]

async def emit(cid: int, f: CallFacet) -> None:
    await anyio.sleep(0.02)  # API or LLM call
    await tx.send((cid, f))

async def fan_out() -> None:
    async with tx, anyio.create_task_group() as p:
        for facet in FACETS:
            p.start_soon(emit, 101, facet)

async def main() -> None:
    async with anyio.create_task_group() as tg:
        tg.start_soon(consume)
        tg.start_soon(fan_out)

anyio.run(main)
```

  </template>
  <template #right>

```csharp{7-9,12-14,20-25,37-42}
using System.Threading.Channels;

// 1. Native C# 15 union (no `kind` tags needed)
record Urgency(string Level);
record Routing(string Team);
record Keywords(string[] Tags);
public union CallFacet(
  Urgency, Routing, Keywords
);

// 2. Single channel carrying (Id, Facet)
var ch = Channel.CreateUnbounded<
  (int Id, CallFacet Facet)
>();

// 3. Single consumer with exhaustive switch
async Task ConsumeAsync() {
  var reader = ch.Reader.ReadAllAsync();
  await foreach (var (id, facet) in reader) {
    var summary = facet switch {
      Urgency u => $"urgency={u.Level}",
      Routing r => $"team={r.Team}",
      Keywords k => $"tags={k.Tags.Length}",
      null => "empty"
    };
    Console.WriteLine($"Call #{id}: {summary}");
  }
}

// 4. Fan out writes, then complete the channel
async Task ProduceAsync(CallFacet facet) {
  await Task.Delay(20); // API or LLM call
  await ch.Writer.WriteAsync((101, facet));
}

var consumer = ConsumeAsync();
await Task.WhenAll(
  ProduceAsync(new Urgency("High")),
  ProduceAsync(new Routing("Billing")),
  ProduceAsync(new Keywords(["vip"]))
);
ch.Writer.Complete();
await consumer;
```

  </template>
</CodeSplitter>

::: warning Preview
C# 15 [unions](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/union) are a preview feature.  Syntax and behavior can change before release.
:::

Notice what this buys you on each side:

- **No locks on the aggregator**: Even if dozens of producer tasks finish at the same millisecond, the single reader loop owns the aggregation state (a plain `dict` in Python, a plain `Dictionary<int, ...>` in C# -- no `ConcurrentDictionary` needed).
- **Checked fan-in**: Because `CallFacet` is a union, adding a fourth facet (say, `Sentiment`) triggers a compiler warning (`CS8509`) on the C# reader's `switch` until you handle it.  In Python, `ty` flags the `assert_never(never)` line for the same reason.
- **No `kind` tags**: Each record converts implicitly to `CallFacet` in C#, and in Python `match` narrows on the class, so you don't need a `kind: Literal[...]` field.  (You *do* need the tag when the data crosses a JSON boundary.  See [Discriminated Unions](./json-serialization.md#discriminated-unions).)

::: tip Idiomatic Python: structured concurrency owns the lifetime
Compare the shutdown story: in C# you remember to call `Writer.Complete()` after `Task.WhenAll(...)`.  In the `anyio` version, `async with tx, anyio.create_task_group() as p:` closes the send side automatically when the inner task group exits (which is when every producer has finished), and the receive loop ends by itself.  If a producer raises, the task group cancels its siblings and the exception propagates.  Don't write a "poison pill" sentinel and a manual counter of live producers.
:::

::: tip Great for streaming SSE and LLM pipelines too
In C#, `channel.Reader.ReadAllAsync()` returns an `IAsyncEnumerable<T>`, so it plugs right into ASP.NET Core Server-Sent Events (SSE).  In Python, a receive stream is an async iterator, so you can `yield` from it in an async generator and give that to a FastAPI `StreamingResponse` (see [Generators and Yield](./generators-yield.md)).  Multiple upstream tasks write tokens or events into one stream while your HTTP endpoint streams them straight out to the client.
:::

## Run the Examples

Both examples on this page have a runnable Python script (`uv run python <file>`) and a runnable `.NET 11` file-based app in the repo:

|Topic|Python|C#|
|--|--|--|
|Bounded producer-consumer|[`basic_channel.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/advanced/channels/basic_channel.py)|[`basic-channel.cs`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/csharp/fileapps/advanced/channels/basic-channel.cs)|
|Concurrent call-log facet fan-in with a union and a single-reader aggregator|[`union_channel_fan_in.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/advanced/channels/union_channel_fan_in.py)|[`union-channel-fan-in.cs`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/csharp/fileapps/advanced/channels/union-channel-fan-in.cs)|

```shell
uv run python src/python/scripts/advanced/channels/union_channel_fan_in.py
dotnet run src/csharp/fileapps/advanced/channels/union-channel-fan-in.cs
```

## Further Reading

- [Official `System.Threading.Channels` docs](https://learn.microsoft.com/en-us/dotnet/core/extensions/channels)
- [`asyncio` queues](https://docs.python.org/3/library/asyncio-queue.html) and [`anyio` memory object streams](https://anyio.readthedocs.io/en/stable/streams.html#memory-object-streams)
- [C# Discriminated Unions and .NET Channels](https://chrlschn.dev/blog/2024/07/csharp-discriminated-unions-and-dotnet-channels/) (written with `OneOf` before C# 15 native unions landed -- same pattern, less boilerplate now!)
- [.NET Task Parallel Library vs `System.Threading.Channels`](https://chrlschn.dev/blog/2023/10/dotnet-task-parallel-library-vs-system-threading-channels/)
- [LLMs with .NET SSE + Channels](https://chrlschn.dev/blog/2024/05/need-for-speed-llms-beyond-openai-w-dotnet-sse-channels-llama3-fireworks-ai/)
