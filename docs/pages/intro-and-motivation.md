# Intro and Motivation

::: info An AI-translated edition, built for humans
This guide is an **AI-translated edition** of the human-written [TypeScript is Like C#](https://typescript-is-like-csharp.chrlschn.dev/) guide (the [git history](https://github.com/CharlieDigital/typescript-is-like-csharp) shows it was written by hand).  The structure, voice, and examples are adapted to Python, and every code sample here is runnable, type-checked with `ty`, and linted with `ruff`.  It is a **learning resource for humans**: Python developers evaluating C#, and C# developers mapping what they know to modern typed Python.
:::

Many folks haven't followed C# since it was bound to the Windows-only ***.NET Framework*** (dark days...) and carry misperceptions about it.  Today's ***.NET 11*** is open source, cross-platform, and well supported on Windows, Mac, and Linux.

Meanwhile, Python grew up too.  Modern Python is typed (`list[str]`, `str | None`), validated (Pydantic), and checked (`ty`, `ruff`).  Python and C# are *converging*: records and dataclasses, pattern matching, `async`/`await`, generics, and f-strings versus interpolated strings.

This guide shows how similar the two are and where C# and .NET can solve pain points that teams running **Python on the backend** run into.

Every example lives in [the GitHub repo](https://github.com/CharlieDigital/python-is-like-csharp) as a runnable script (`src/python/scripts/`) or a .NET file-based app (`src/csharp/fileapps/`).  And if you are wondering whether any of this matters when agents write the code, see [C# for the AI Age](csharp-for-the-ai-age.md).

## Are They *Really* Similar?

|Feature|Python|C#|Notes|
|--|:--:|:--:|--|
|**`async/await` concurrency?**|✅|✅|Same model; Python's `asyncio` runs on one thread, C#'s `Task` is also parallel|
|**`try`/`except`/`finally`?**|✅|✅|Same model; Python adds `else` and favors EAFP|
|**Classes and inheritance?**|✅|✅|C# is single-inheritance plus interfaces; Python allows multiple inheritance|
|**Records / data classes?**|✅|✅|`@dataclass` and `BaseModel` versus `record`|
|**Pattern matching?**|✅|✅|`match`/`case` versus `switch` and `is` patterns (C# goes further)|
|**Generics?**|✅|✅|`class Box[T]` versus `class Box<T>`; Python's are erased at runtime|
|**Decorators / attributes?**|✅|✅|`@route("/")` versus `[Route("/")]`|

Just a preview of how close the syntax is:

<CodeSplitter>
  <template #left>

```python
class MobileDevice:
    def call(self, recipient: int) -> None:
        print(f"Calling: {recipient}")


class AndroidPhone(MobileDevice): ...


class ApplePhone(MobileDevice): ...


pixel = AndroidPhone()
pixel.call(1234567)  # "Calling: 1234567"
```

  </template>
  <template #right>

```csharp
class MobileDevice {
  public void Call(int recipient) {
    Console.WriteLine($"Calling: {recipient}");
  }
}

class AndroidPhone : MobileDevice { }

class ApplePhone : MobileDevice { }

var pixel = new AndroidPhone();
pixel.Call(1234567); // "Calling: 1234567"
```

  </template>
</CodeSplitter>

[More](./basics/classes.md) | [Collections](./basics/collections.md) | [FastAPI vs Minimal API](./intermediate/fastapi-vs-minimal-api.md) | [Litestar vs Controller API](./intermediate/litestar-vs-controller-api.md) | [Databases and ORMs](./intermediate/databases-and-orms.md)

## The Problem with Dynamic Typing

Python is dynamically typed, and that is a big part of why it is productive.  It is also why large Python backends get hard to change.  Look at the lifecycle from dev to build to runtime:

|Lifecycle|Python|C#|
|--|--|--|
|**Dev**|Type hints are optional.  Where present, `ty` (or Pyright, mypy) uses them.|Types are required and always present.|
|**Build**|There is no build.  Type checking is a separate step you must remember to run in CI.|The compiler is the type checker.  Output is IL or a native binary (AOT).|
|**Runtime**|*Hints are ignored* 😱.  Data crossing a boundary needs a validator ([Pydantic](https://docs.pydantic.dev/)).|Type metadata is enforced at runtime.  A bad JSON payload fails in the deserializer.|

The good news is that **Pydantic and `ty` close most of this gap**, and the Python ecosystem has moved that way fast.  FastAPI validates request bodies with Pydantic, and Litestar validates against whatever model type you declare (Pydantic, `msgspec`, or dataclasses), so the failure mode is a clean `4xx` instead of a corrupted row.  The cost is that it is *opt-in*, and that you need to know a pile of conventions (`BaseModel` at the edges, dataclasses inside, `Annotated` for metadata) to get it right.

<CodeSplitter>
  <template #left>

```python
from pydantic import BaseModel


class EventTypeEditParams(BaseModel):
    title: str | None = None
    raw_slug: str | None = None
    length: int | None = None
    schedule_id: int | None = None
```

  </template>
  <template #right>

```csharp
record EventTypeEditParams(
  string? Title,
  string? RawSlug,
  int? Length,
  int? ScheduleId
);

// The type itself enforces the data types
```

  </template>
</CodeSplitter>

That is close to identical.  The difference is that in C# this is just *how types work*, while in Python it is a library you chose.  In an untyped handler (`def create(payload: dict)`), nothing checks anything, and `ty` has nothing to say.

[Sam Cox of Tracebit has a great writeup on why they chose C# for the backend](https://tracebit.com/blog/why-tracebit-is-written-in-c-sharp) and outlines many of the compelling motivations:

> Professionally, I’ve worked in large and critical codebases in Python and TypeScript. I’ve seen the value they can bring (ecosystem, hiring, Engineer ramp times) but I’ve also experienced what felt like real drawbacks (dynamic typing, packaging & dependencies, maintaining large codebases).

## Throughput, Memory, and the GIL

CPython's global interpreter lock (GIL) lets one thread run Python bytecode at a time.  Python 3.14 and 3.15 offer an officially supported optional free-threaded build ([PEP 779](https://peps.python.org/pep-0779/)), but most production web servers still run on standard CPython with one process per core.  Each process carries its own copy of the interpreter, your imports, and your caches, so memory climbs with core count.

.NET is a multi-threaded runtime: one process, all cores, shared memory.  Here are [HttpArena](https://http-arena.com/) HTTP/1.1 results (live as of 2026-12-11; requests per second at 4,096 connections, RAM on the second line):

|Profile|FastAPI (Python)|Litestar (Python)|Carter (.NET)|
|--|--|--|--|
|**Baseline**|298,664<br>4.9 GiB|316,185<br>4.4 GiB|**1,307,998**<br>***409 MiB***|
|**JSON Comp**|101,178<br>5.1 GiB|134,515<br>4.6 GiB|**392,542**<br>***592 MiB***|
|**Composite**|848|947|**2,192**|

That is roughly 4x the requests on a twelfth of the memory against FastAPI, and about 4x against Litestar.  See [C# for the AI Age](csharp-for-the-ai-age.md#performance-capacity-and-throughput) for the full table.  Python can be fast enough for many services, and Python's own Sanic and Robyn post bigger numbers.  But when you pay for cores and gigabytes, the gap shows up on the invoice.

## Packaging and Deployment

`uv` fixed a lot of Python packaging and supports everyday workflows.  Even so, a Python deploy is an interpreter, a virtual environment, native wheels that must match your platform, and a lockfile.  A .NET deploy is `dotnet publish`: a framework-dependent folder, a self-contained directory, or (with [Native AOT](https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/)) one native binary with fast startup.  See [Packages vs Projects](./basics/projects.md).

## Why C#

- **Easy to learn.**  Read the [Basics](./basics/variables.md) and you will see the shapes are familiar.
- **Strongly typed yet flexible.**  Inference (`var`), tuples, records, pattern matching, and [unions](./basics/unions-and-closed-hierarchies.md) (C# 15).
- **Batteries included.**  HTTP, DI, JSON, OpenAPI, logging, auth, and EF Core ship from Microsoft.
- **Great tooling and docs.**  One `dotnet` CLI, hot reload, VS Code (free) or Rider, and cohesive [Microsoft Learn](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/) documentation.
- **Still evolving.**  [C# 15](https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-15) and [.NET 11](https://learn.microsoft.com/en-us/dotnet/core/whats-new/dotnet-11/overview) keep trimming boilerplate.

C# is not the answer for everything.  Python is still the right call for data science, ML, notebooks, and glue scripts, and its ecosystem there is unmatched.  This guide is about *serious backend APIs*.

## Common Myths

- **"C# requires Visual Studio and expensive licenses."**  No.  VS Code with the C# extension is free.
- **".NET is Windows only."**  That was .NET Framework.  The numbered versions (.NET 6 through 11) run on Linux, macOS, and Windows, on x64 and Arm64.
- **".NET is hard to learn."**  That's why this doc exists 😅.
