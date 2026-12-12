# Generators and `yield`

Python and C# both use **generator functions** and the `yield` keyword to produce values lazily, one at a time, without building an intermediate collection in memory.  In Python, any function that contains `yield` becomes a generator.  The function pauses at each `yield` and resumes when the caller asks for the next value (via `next()` or a `for` loop).  That makes generators great for lazy evaluation, large files, and streams where you only want the values on demand.

In C#, the same idea is spelled `yield return` inside a method that returns `IEnumerable<T>` (or `IAsyncEnumerable<T>` when it also needs `await`).  Values come back through `MoveNext()` and `Current`, but you almost never write that by hand.  A `foreach` does it for you.

A key benefit on both sides: a generator doesn't store the whole sequence.  It keeps a small bit of state (where it paused and its local variables), which makes it efficient for large datasets and even infinite sequences.

## Example

Here is a single stream that "virtualizes" two different API calls.  The caller never knows (or cares) that the values came from two sources:

<CodeSplitter>
  <template #left>

```python{13,16,20,24}
import asyncio
from collections.abc import AsyncGenerator

# An API call that produces events
async def get_gcal_events() -> list[str]:
    return ["gcal-1", "gcal-2"]

# An API call that produces events
async def get_o365_events() -> list[str]:
    return ["o365-1", "o365-2"]

# Async generator: both sets, one stream
async def get_events() -> AsyncGenerator[str]:
    gcal = await get_gcal_events()
    for evt in gcal:
        yield evt  # 👈 Yield

    o365 = await get_o365_events()
    for evt in o365:
        yield evt  # 👈 Yield

async def main() -> None:
    # It looks like a single stream 👇
    async for evt in get_events():
        print(evt)

asyncio.run(main())
```

  </template>
  <template #right>

```csharp{14,17,22,27}
// An API call that produces events
var GetGcalEvents = async () =>
  await Task.FromResult<string[]>([
    "gcal-1", "gcal-2"
  ]);

// An API call that produces events
var GetO365Events = async () =>
  await Task.FromResult<string[]>([
    "o365-1", "o365-2"
  ]);

// Async generator that virtualizes the sets
async IAsyncEnumerable<string> GetEvents() {
  var gcalEvents = await GetGcalEvents();
  foreach (var evt in gcalEvents) {
    yield return evt; // 👈 Yield
  }

  var o365Events = await GetO365Events();
  foreach (var evt in o365Events) {
    yield return evt; // 👈 Yield
  }
}

// It looks like a single stream 👇
await foreach (var evt in GetEvents()) {
  Console.WriteLine(evt);
}
```

  </template>
</CodeSplitter>

Generators are very useful when working with multiple streams or multiple sources of collections.  The underlying sets get "virtualized" into one contiguous iterator, and you avoid allocating a combined collection (handy for large streams of data).

Both sides read the same way: `async def` + `yield` pairs with `async for` in Python, and `async IAsyncEnumerable<T>` + `yield return` pairs with `await foreach` in C#.  [This script](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/advanced/generators_yield/async_generator_yield.py) runs the Python side as-is.

::: info The return type annotation
The return type of an async generator is `AsyncGenerator[YieldType]`.  Older code writes `AsyncGenerator[str, None]`, where the second parameter is the type you can `.asend()` into the generator (`None` for almost everyone).  Since Python 3.13 that second parameter has a default, so `ruff` (rule `UP043`) will ask you to drop it.

If you only ever iterate, `AsyncIterator[str]` is a fine (and looser) annotation too.
:::

## `yield from`

C# has no equivalent of `yield from`.  If you want to forward every value from another sequence, you loop and `yield return` each one.  Python's `yield from` hands control to a sub-iterator for you and passes the values straight through:

<CodeSplitter>
  <template #left>

```python{14,15}
from collections.abc import Iterator

def gcal_events() -> Iterator[str]:
    print("(calling Google Calendar)")
    yield "gcal-1"
    yield "gcal-2"

def o365_events() -> Iterator[str]:
    print("(calling Office 365)")
    yield "o365-1"
    yield "o365-2"

def get_events() -> Iterator[str]:
    yield from gcal_events()
    yield from o365_events()

events = get_events()  # Nothing has run yet

print(next(events))  # Calls gcal; "gcal-1"
for evt in events:   # Resumes where it paused
    print(evt)
```

  </template>
  <template #right>

```csharp{14-16,18-19}
IEnumerable<string> GcalEvents() {
  Console.WriteLine("(calling Google Calendar)");
  yield return "gcal-1";
  yield return "gcal-2";
}

IEnumerable<string> O365Events() {
  Console.WriteLine("(calling Office 365)");
  yield return "o365-1";
  yield return "o365-2";
}

IEnumerable<string> GetEvents() {
  // No `yield from`: loop and re-yield
  foreach (var evt in GcalEvents()) {
    yield return evt;
  }
  foreach (var evt in O365Events()) {
    yield return evt;
  }
}

var events = GetEvents(); // Nothing has run yet

foreach (var evt in events) {
  Console.WriteLine(evt);
}
```

  </template>
</CodeSplitter>

Both languages are *lazy*: calling `get_events()` / `GetEvents()` doesn't run a single line of the body.  The code in `gcal_events` doesn't execute (and the "calling Google Calendar" line doesn't print) until you ask for the first value.  [This script](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/advanced/generators_yield/yield_from_delegation.py) shows that with `next()`.

::: warning Async generators can't `yield from`
`yield from` is a syntax error inside `async def`.  In an async generator, loop with `async for` (or `for`) and `yield` each value.
:::

::: tip Idiomatic Python: don't write the loop at all
When you only need to glue iterables together, reach for [`itertools.chain`](https://docs.python.org/3/library/itertools.html#itertools.chain) or a generator expression instead of a hand-rolled generator function:

```python
from itertools import chain

events = chain(gcal_events(), o365_events())
shouting = (evt.upper() for evt in events)
```

This is the same space that LINQ's `Concat` and `Select` occupy in C#.  Write a generator function when you need statements (`await`, `try`, branching) between the yields.
:::

## Pairing with Channels

::: tip
In C#, generators pair nicely with `System.Threading.Channels` to combine multiple async streams concurrently *and in parallel*.  In Python, the equivalent is an `anyio` memory object stream or an `asyncio.Queue`.  See [Channels](./channels.md).
:::

## Streaming JSON Lines

An async generator is also the natural shape for a streaming HTTP response.  In .NET, [`JsonSerializer.SerializeAsyncEnumerable`](https://learn.microsoft.com/en-us/dotnet/api/system.text.json.jsonserializer.serializeasyncenumerable?view=net-11.0) takes a `topLevelValues: true` flag that writes each item as its own top-level JSON value (one per line) instead of one big array.

In Python, you serialize each item as it comes out of the generator.  Pydantic's `TypeAdapter.dump_json` returns `bytes`, so each line is one `yield`:

```python{15-16}
from collections.abc import AsyncGenerator
from pydantic import BaseModel, TypeAdapter

class CalendarEvent(BaseModel):
    id: str
    source: str

async def get_events() -> AsyncGenerator[CalendarEvent]:
    ...  # Same shape as the example above

async def json_lines() -> AsyncGenerator[bytes]:
    adapter = TypeAdapter(CalendarEvent)

    async for evt in get_events():
        # One top-level JSON value per line
        yield adapter.dump_json(evt) + b"\n"
```

Hand `json_lines()` to FastAPI's `StreamingResponse(json_lines(), media_type="application/x-ndjson")` and the client receives each event as soon as it's produced.  More on Pydantic and `System.Text.Json` in [JSON Serialization](./json-serialization.md).  The full, runnable version is [`json_lines_stream.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/advanced/generators_yield/json_lines_stream.py).

## More Reading

- [Python generators](https://docs.python.org/3/howto/functional.html#generators)
- [PEP 255 -- Simple Generators](https://peps.python.org/pep-0255/) and [PEP 525 -- Asynchronous Generators](https://peps.python.org/pep-0525/)
- [`collections.abc.AsyncGenerator`](https://docs.python.org/3/library/collections.abc.html#collections.abc.AsyncGenerator)
- [C# `yield return`](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/statements/yield)
- [C# `IAsyncEnumerable<T>`](https://learn.microsoft.com/en-us/archive/msdn-magazine/2019/november/csharp-iterating-with-async-enumerables-in-csharp-8)
