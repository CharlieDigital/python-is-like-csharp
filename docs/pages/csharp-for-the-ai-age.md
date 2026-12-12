# C# for the AI Age

In this AI age, should teams still care about the programming language?  The runtime?  Python is the default language of AI, so why leave it?  Why not write everything in Rust?

These are questions that many teams are probably asking themselves now as AI coding has exploded.  In the past, a Python developer would be reluctant to write Rust or C# because of the lift in both syntax and runtime model.  Now with AI, those are less of a concern.

But perhaps teams should consider an alternate: now that a team can write code in any language and runtime, *should they choose C# and .NET for the backend*?

The answer is ***yes*** *teams should consider C# more than ever in the AI age*.  Python still owns notebooks, data science, and model code, and none of this changes that.  This page is about serious, high-volume backend APIs.

## Human Review is Still Useful

You might have deduced it by now 😅 but modern typed Python and C# are quite similar and if you can read one, then you can *largely* read the other.

But if you need to review some code that an agent writes in Rust or Go with no background in either language, would you feel comfortable being able to read the code?

If you believe that humans still need to review the code, even if minimally, then choosing a language that is familiar enough is still a big win when it matters.

As you'll see throughout this guide, C#'s framework level components are also quite familiar and easy to understand if you are coming from FastAPI, Litestar, or Flask.  Code can still be grokked by a human when needed.

See:

- [FastAPI vs Minimal API](./intermediate/fastapi-vs-minimal-api.md)
- [Litestar vs Controller API](./intermediate/litestar-vs-controller-api.md)

## The Agentic Inner Loop

In the agentic era, one of the keys of building an "agent-friendly" codebase is to speed up "the inner loop".

This describes how quickly a coding agent can get feedback on source code generation.  The faster an agent can iterate and receive a signal, the faster and more efficiently the agent can work.

The loop has different layers with different characteristics:

|Loop|Cost|Why?|
|--|--|--|
|**Inner**: Types, linters, and analyzers|***Low***|These run fast and provide rapid feedback.  Typed languages with linters and analyzers provide agents a fast mechanism to *statically* verify the code.  Type-optional, duck-typed languages benefit from adopting type checkers (`ty`, Pyright, mypy), linters (`ruff`), and schema packages (Pydantic).|
|**Middle**: Build|***Moderate***|A build pass can expose type errors, but full builds can be costly compared to running a type check, a linter, or an analyzer.  Python has no build, so this layer is mostly the test suite.|
|**Outer**: Run|***High***|Running the application to verify is the most costly.  E2E and integration tests that require the running application are not only slower, but can be harder to coordinate and reduce concurrency as passes may require serialization of scenarios.  Languages that have strong enforcement of static type checks can reduce the chance/rate of errors at this layer through the type system itself.|

When evaluated through this lens, C# emerges as a very strong contender.  But Python is not out of the race, because the Python inner loop got a lot faster.

### Type Safety

Unlike Python, C# is not type-optional.  Python's type system is *gradual*: a function with no annotations is accepted by every checker, and an `Any` silently turns checking off for everything it touches.  C# requires named types across public boundaries (and `object` can be avoided with analyzer rules).

This improves the confidence in verification via static analysis as type inference is always backed by explicitly declared types.

Research shows that agents benefit from types because it provides them an early signal of correctness:

[Why AI is pushing developers toward typed languages](https://github.blog/ai-and-ml/llms/why-ai-is-pushing-developers-toward-typed-languages/)

> With AI tools and agents producing larger volumes of code and features than ever, it only makes sense that reliability is more critical. And… that is where typed languages win the debate. Not because untyped languages are “bad,” but because ***types catch the exact class of surprises that AI-generated code can sometimes introduce.***

[Language Plasticity is More Important Than Ever](https://blog.dlang.org/2026/08/10/language-plasticity-is-more-important-than-ever/)

> Dynamic languages shine for rapid iteration, but their flexibility can demand extra tokens from the LLM. In duck-typed environments like Python or JavaScript, a variable’s behavior emerges only through usage. When an LLM builds context, it often needs surrounding code, comments, or explicit hints to infer “this variable quacks like a list here, but might be something else later.”
>
> ***The result? When using LLMs with duck-typed languages, the model often spends more tokens reconstructing intent.***

[Strongly Typed Languages Yield Lower Perplexity in Code Completion Across Eighteen Models](https://bioengineer.org/strongly-typed-languages-yield-lower-perplexity-in-code-completion-across-eighteen-models/)

> ...large language models exhibit systematically higher confidence when predicting tokens in strongly typed programming languages than in dynamically typed scripting languages.
>
> ...languages enforcing formal type disciplines, most notably ***Java, Go, and C#, consistently yield lower perplexity scores than flexible scripting environments such as Perl, Ruby, and Shell.***

::: tip 🔑 Key takeaway
Explicit types help agents get early signals of incorrect code.  C# 15 union types, closed hierarchies, and switch expressions are powerful tools for agents.
:::

### How `ty` and Pydantic Shrink the Python Inner Loop

If you are staying on Python, the answer is not "give up on types".  It is *make the types mandatory in your project*.  [`ty`](https://docs.astral.sh/ty/) is fast enough to run on every edit, so an agent that writes a bad attribute name hears about it in milliseconds, long before a test run:

<CodeSplitter>
  <template #left>

```python
class Candidate(BaseModel):
    email: str
    yoe: int


def is_senior(c: Candidate) -> bool:
    return c.years_of_exp >= 5
# error[missing-attribute]: Object of
#   type `Candidate` has no attribute
#   `years_of_exp`
```

  </template>
  <template #right>

```csharp
record Candidate(string Email, int Yoe);

bool IsSenior(Candidate c) {
  return c.YearsOfExp >= 5;
}
// error CS1061: 'Candidate' does not
// contain a definition for 'YearsOfExp'
```

  </template>
</CodeSplitter>

Both stop the mistake before it runs.  The difference is who *requires* it.  In C#, the build fails.  In Python, nothing fails unless your CI runs `ty check` and your team bans untyped code.  A practical Python baseline for an agent-friendly repo:

- `ty check` and `ruff check` on every save and in CI, with zero tolerance for new errors.
- `BaseModel` (or `msgspec.Struct`) on every boundary so that bad data fails at the edge, not three layers down.
- No bare `dict` or `Any` in public signatures.
- Typed ORM models (SQLAlchemy 2.0 `Mapped[...]`) so that queries are checked too.

::: tip 🔑 Key takeaway
Python can get most of the inner-loop benefit with `ty`, `ruff`, and Pydantic.  The work is *keeping them mandatory*.  In C#, the compiler enforces it for you.
:::

### Entity Framework Core (EF Core) is Even More Powerful

EF Core has always been one of the biggest draws of .NET for building business applications heavy in CRUD (see [Databases and ORMs](./intermediate/databases-and-orms.md)).

It models the Unit of Work pattern, provides typed runtime queries, performs nearly as well as hand-rolled SQL, and is still flexible enough to be used with raw SQL when needed.  SQLAlchemy 2.0 with `Mapped[...]` columns is the closest Python analogue and `ty` understands it.  The two look alike:

<CodeSplitter>
  <template #left>

```python{4}
seniors = session.scalars(
    select(Candidate)
    .join(Candidate.position)
    .where(Candidate.yoe >= 5, Position.is_open)
    .order_by(Candidate.yoe.desc())
).all()

session.add(
    Candidate(email="ada@example.com", yoe=10)
)
session.commit()

# select(Candidate).where(
#   Candidate.years_of_exp >= 5)  # ❌ ty
```

  </template>
  <template #right>

```csharp{2}
var seniors = await db.Candidates
  .Where(c => c.Yoe >= 5 && c.Position.IsOpen)
  .OrderByDescending(c => c.Yoe)
  .ToListAsync(ct);

db.Candidates.Add(
  new Candidate { Email = "ada@example.com" }
);
await db.SaveChangesAsync(ct);

// db.Candidates.Where(
//   c => c.YearsOfExp >= 5) // ❌ Compile error
```

  </template>
</CodeSplitter>

In the agent era, EF Core's code-first approach is a big bonus because it allows for build-time checks against the database schema (effective to degrees, of course).  This allows agents to write analyzer and compile time checked code and perform verification *before* running expensive integration tests.

### Verification via Roslyn Analyzers

C# is also a bit unique in that [its compiler (Roslyn) itself is written in C#](https://github.com/dotnet/roslyn)!

The Roslyn compiler allows static and compile-time introspection of the code [via analyzers](https://learn.microsoft.com/en-us/visualstudio/code-quality/roslyn-analyzers-overview?view=visualstudio) that can examine the code and suggest fixes.  This is an extremely powerful tool to enforce correct patterns in agent generated code through the compiler.

Python has excellent linters: `ruff` ships hundreds of rules and is very fast.  Writing a *custom* project rule ("every route must declare a response model") usually means a flake8 or Pylint plugin, or a Semgrep rule, which is a different language and toolchain from your application.

::: tip 🔑 Key takeaway
Roslyn analyzers allow writing C# to verify C# and enforce best practices and patterns, giving agents powerful tools to verify code statically.
:::

### Source Generators

Source generators take advantage of Roslyn to produce C# code at compile time.  This is *extremely useful* for agents because it allows for a significant reduction in **boilerplate** which helps save context.

It also simplifies the pattern understanding that an agent needs when adding new code because complex wiring can be reduced to just an attribute or the presence of a marker interface.

Python's closest tools are decorators, metaclasses, and `@dataclass`.  They generate code *at import time*, at runtime, and a type checker only sees the result if the library opts in with [`dataclass_transform`](https://typing.python.org/en/latest/spec/dataclasses.html#dataclass-transform).  The C# generator output exists as a real file on disk that the compiler type checks and an agent can read.

For example, with .NET's built-in `[LoggerMessage]` generator, the agent only writes the attribute and a `partial` method signature:

```csharp{3-4}
// 📄 CandidateLog.cs (what the agent writes)
public static partial class CandidateLog {
  [LoggerMessage(LogLevel.Information, "Created {Email} ({Yoe} yrs)")]
  public static partial void Created(this ILogger log, string email, int yoe);
}
```

At compile time, Roslyn emits the zero-allocation implementation into `CandidateLog.g.cs`:

```csharp
// 📄 CandidateLog.g.cs (generated at compile time)
partial class CandidateLog {
  private static readonly Action<ILogger, string, int, Exception?> _created =
    LoggerMessage.Define<string, int>(
      LogLevel.Information,
      new EventId(1, nameof(Created)),
      "Created {Email} ({Yoe} yrs)"
    );

  public static partial void Created(this ILogger log, string email, int yoe) {
    if (log.IsEnabled(LogLevel.Information)) {
      _created(log, email, yoe, null);
    }
  }
}
```

Generators were traditionally a relatively *niche* technique used mostly by more advanced teams, but AI makes them a broadly accessible tool for teams to write low-boilerplate, high-performance code (reflection free!).

::: tip 🔑 Key takeaway
Source generators are beneficial for agents because they remove boilerplate and thus reduce both tokens-in as well as expensive tokens-out!
:::

### CSharpRepl

One of the biggest "hacks" that the .NET platform has for agentic coding is the CSharpRepl "hack".

[CSharpRepl is a commandline REPL](https://fuqua.io/CSharpRepl/) that lets developers (or agents!) write C# in a CLI and execute it in a *read-eval-print-loop*.  Python has had a great REPL forever, so this alone is not a win over Python.

However, *what if it were possible to directly REPL into a **running** application*?  What if it were possible to wrap or replace *running, executable code at the function level*?  That means an agent can literally "touch" the insides of a running application (including in memory state) and manipulate it in all dimensions!

In fact, this is exactly what CSharpRepl can do and it gives agents *superpowers* when it comes to diagnosing runtime issues (no rebuild! read the running state!) and rapidly iterating.  Python 3.14 added a [safe interface for attaching a debugger to a running process](https://peps.python.org/pep-0768/), which covers the "read the running state" half.

Check out the original blog post by the library author: *[Injecting a C# REPL into a running .NET process](https://fuqua.io/blog/2026/06/injecting-a-csharp-repl-into-a-running-net-process/)*

::: tip 🔑 Key takeaway
CSharpRepl is a very unique tool and allows agents to freely manipulate the running application code without rebuilding while maintaining runtime state.  This allows agents to rapidly iterate and easily diagnose runtime issues that require state.
:::

### Tooling and Platform Stability

The Python ecosystem is notorious for the variety of tooling available.  `pip`, `pip-tools`, `poetry`, `pdm`, `hatch`, `pixi`, `conda`, and `uv`; `venv`, `virtualenv`, and `pyenv`; `black`, `flake8`, `isort`, and `ruff`; `mypy`, `pyright`, and `ty`.  JS/TS has the same problem.

`uv`, `ruff`, and `ty` have consolidated a lot of this, and they all come from one vendor, Astral.  That is a real improvement.  .NET's all-in-one `dotnet` has been stable, well documented, and reduces the choices and ambiguity in the workspace.

The language and platform have also been remarkably stable since the .NET Framework and .NET Core split with retention of feature support being extremely high (to the extent that many consider C#'s keyword space to be bloated).  Python has had its own transitions (the 2 to 3 migration, the removal of `distutils`, the move from `setup.py` to `pyproject.toml`) and a steady stream of deprecations in the standard library.

Of course Rust is all the rage, but .NET still has many benefits for teams that want to move fast.  Here is how the two stack up for a typical backend web API:

|Aspect|.NET (C#)|Python|
|--|--|--|
|**Clean builds & dependencies**|Fast. NuGet restores pre-compiled `.dll` assemblies, so `dotnet build` only compiles your code into lightweight IL.|No build step.  `uv sync` is quick, but native wheels (e.g. `psycopg`, `cryptography`) must exist for your platform and Python version.|
|**Edit-compile-test loop**|Fast incremental `dotnet build` and `dotnet test`, plus built-in `dotnet watch` hot reload.|Instant: edit and run.  `uvicorn --reload` and `pytest` are fast, but nothing caught the bug until you ran the code (or `ty`).|
|**Package management & stdlib**|`dotnet` + NuGet + large first-party stdlib (HTTP, DI, JSON, OpenAPI, logging, auth, crypto included).|`uv` + PyPI.  A great stdlib for scripting, but a web API still pulls in a framework, an ASGI server, Pydantic, and an ORM from third parties.|
|**Ergonomics & reviewability**|Garbage-collected with a familiar syntax; low friction for business logic and human review.|The most readable of the bunch, with types as opt-in metadata.|
|**Metaprogramming**|Roslyn analyzers and incremental source generators are written in plain C# and run inside the compiler and IDE.|Decorators, metaclasses, and import hooks run at runtime; powerful, and mostly invisible to static tools.|
|**Runtime profile**|Near-native throughput via RyuJIT (or Native AOT for fast cold starts), with GC overhead on tiny targets.|Interpreted, GIL-bound CPU work, and one process per core for scale.  Excellent C/Rust-backed libraries for numeric work.|

Rust will offer the highest performance with the lowest resource usage, but .NET offers many benefits for teams building CRUD backend web APIs.

::: tip 🔑 Key takeaway
.NET's unified tooling and stable surface area means that agents need less guidance and fewer tool calls (e.g. using CLI to introspect) because of the stability of the platform.
:::

## Performance, Capacity, and Throughput

Something that doesn't change is that *C# is still fast*.  In fact, I would make the case that AI generated C# has a high chance of being faster than hand-rolled C# because the advanced techniques are now more accessible than ever.  From using array pools to `Span<T>` to unmanaged memory to `System.Threading.Channels`; techniques that would have required more expertise in the past to use are now within reach of every developer.

The .NET runtime is very competitive and up there with Rust and Go.  Why does this matter?  At the end of the day, runtime performance (in terms of request throughput) and efficiency (in terms of memory usage) result in a more compact infrastructure footprint for the same volume and cost.

![HttpArena composite throughput, memory, and cost by language (Nov 27, 2026 snapshot)](../assets/http-arena-language-comparison.png)

The chart above is an earlier snapshot.  The live numbers below were pulled on 2026-12-11.  They compare FastAPI and Litestar on Python, Elysia on Bun, Carter on .NET minimal web APIs, and Spring Boot on Java across key [HttpArena](https://http-arena.com/) HTTP/1.1 throughput profiles (each cell lists requests per second and p99 latency, with RAM on the second line; the throughput leader is in **bold** and the memory winner is in ***bold italic***):

| Profile                        | FastAPI (Python)              | Litestar (Python)             | Elysia (Bun)                      | Carter (.NET)                          | Spring Boot (Java)             |
| ------------------------------ | ----------------------------- | ----------------------------- | --------------------------------- | -------------------------------------- | ------------------------------ |
| **Baseline** (4,096 conns)     | 298,664, 21.30ms<br>4.9 GiB   | 316,185, 17.10ms<br>4.4 GiB   | **1,446,994**, 8.58ms<br>1.9 GiB  | 1,307,998, 8.66ms<br>***409 MiB***     | 259,473, 16.10ms<br>2.5 GiB    |
| **Short-lived** (4,096 conns)  | 273,929, 79.20ms<br>6.2 GiB   | 290,401, 74.60ms<br>5.4 GiB   | **1,264,437**, 11.90ms<br>1.9 GiB | 458,353, 11.80ms<br>***127 MiB***      | 208,860, 18.20ms<br>2.4 GiB    |
| **Async Delay** (32,000 conns) | 190,420, 284.60ms<br>6.0 GiB  | 276,687, 183.40ms<br>4.9 GiB  | **1,155,316**, 47.40ms<br>5.8 GiB | 1,147,837, 47.60ms<br>***1.2 GiB***    | 19,167, 1.11s<br>1.3 GiB       |
| **JSON Comp** (4,096 conns)    | 101,178, 537.40ms<br>5.1 GiB  | 134,515, 403.60ms<br>4.6 GiB  | 322,182, 29.60ms<br>2.2 GiB       | **392,542**, 39.10ms<br>***592 MiB***  | 198,628, 20.10ms<br>2.4 GiB    |
| **JSON Comp** (16,384 conns)   | 98,959, 717.50ms<br>5.2 GiB   | 132,367, 455.90ms<br>4.6 GiB  | 330,432, 81.80ms<br>2.5 GiB       | **402,179**, 48.70ms<br>***888 MiB***  | 183,986, 55.90ms<br>2.6 GiB    |
| **JSON TLS** (4,096 conns)     | 133,489, 131.52ms<br>5.1 GiB  | 218,456, 82.32ms<br>4.9 GiB   | **925,608**, 36.49ms<br>1.9 GiB   | 534,622, 78.33ms<br>***897 MiB***      | 188,030, -<br>3.2 GiB          |

Notice that Carter takes both compressed JSON profiles (about 4x FastAPI and about 3x Litestar) and ***wins memory on all 6 throughput profiles***.  The best Python entry in this set, Litestar, trails Carter by about 4x on baseline and uses roughly 11x the memory.  The HttpArena H/1.1 composite scores tell the same story: Carter 2,192, Spring Boot 1,067, Litestar 947, FastAPI 848 (Elysia leads this group at 2,605).

Now look at **Latency-10K** (a steady 10,000 requests per second over 1,024 connections), which is closer to a typical production workload than a saturation test:

| Latency-10K | FastAPI (Python)    | Litestar (Python)   | Elysia (Bun)        | Carter (.NET)       | Spring Boot (Java)  |
| ----------- | ------------------- | ------------------- | ------------------- | ------------------- | ------------------- |
| **Score**   | 28.2                | 29.4                | 34.2                | **50.9**            | 50.1                |
| **p99**     | 590us               | 547us               | 660us               | **118us**           | 184us               |
| **CPU**     | 274.3% (~2.7 cores) | 263.7% (~2.6 cores) | 857.9% (~8.6 cores) | 113.7% (~1.1 cores) | **82.9%** (~0.8 cores) |
| **RAM**     | 4.9 GiB             | 4.4 GiB             | 1.7 GiB             | ***145 MiB***       | 510 MiB             |

At the same 10,000 requests per second, FastAPI burns more than twice the CPU of Carter and roughly 35x the RAM.  Python is not slow because of your code; it is slow because of the interpreter and the process-per-core model.

::: info The Python ceiling is not FastAPI
Other Python frameworks do better on raw throughput: Sanic posts 611,737 on baseline (1.6 GiB) and Robyn (a Rust core with a Python API) posts 430,749 (903 MiB).  But they are not what most teams run, and the best of them is still about half of Carter.  See [FastAPI vs Minimal API](./intermediate/fastapi-vs-minimal-api.md) and [Litestar vs Controller API](./intermediate/litestar-vs-controller-api.md) for the code-level comparison.
:::

::: tip 🔑 Key takeaway
C# offers a great balance of ergonomics and approachability while competing very favorably with Rust and Go (Java memory consumption is off the charts...).  For high throughput applications, a C# backend will net lower spend versus Python, Node, or Java.  In the AI age, ***you should seriously consider whether Python is the right runtime for a high-volume CRUD API***, while keeping it for the data and ML work it is best at.
:::

## AI Exploits and Supply Chain Hacks

GitHub's [State of the Octoverse 2020](https://octoverse.github.com/2020/) highlighted the discrepancy in the number of alerts surfaced by Dependabot as a percentage of the active projects in a package manager ecosystem (e.g. PyPI, NPM, NuGet).

It turns out, the .NET ecosystem has one of the lowest average transitive dependencies (attack surface) and one of the lowest rates of alerts.

Aside from that, because of its wide enterprise adoption as well as first party support from Microsoft, it has a long history of being patched expediently when vulnerabilities are detected.  One other advantage is that .NET's massive first party standard libraries and SDKs means that many important dependencies are professionally maintained.

A typical Python web service, by contrast, is assembled from third party packages (an ASGI server, a framework, Pydantic, an ORM, a driver), each with its own maintainers and its own transitive tree.  PyPI has also been a repeated target of typosquatting and malicious-package campaigns.

*This is a big bonus* in an era when exploits have exploded on the back of adversarial AI and software has to defend against multiple vectors of ingress from supply chain to bug exploits.

::: tip 🔑 Key takeaway
C#, .NET, and the large set of first-party dependencies get regular security updates and have highly controlled deploys.  It is still possible to suffer supply chain attacks, but the low rate of transitive dependencies, large set of first party libraries, and professional engineers behind it improve the security profile of the platform.
:::

## Shift in the Ecosystem Challenge

Traditionally, one of the biggest draws of Python has been the breadth of libraries and packages available, especially for data and ML.  That is still true, and .NET will not catch up there.  For *backend web services*, though, .NET has a smaller ecosystem of packages that have high community concentration (meaning many projects use the same defaults).

However, I sense that the paradigm is changing now.  Like other ecosystems, C# is seeing a surge of open source projects from developers now building with AI.  But more importantly, the gap in ecosystem size is less important than ever because AI can build the necessary tooling, tuned to the needs of the team.  And where you do need a Python library, a Python sidecar service next to a .NET API is a common, workable split.

::: tip 🔑 Key takeaway
.NET's OSS ecosystem (few, high community concentration) has often left gaps compared to the richness of the Python ecosystem (many, low community concentration) which made it less attractive when packages were available off the shelf.  However, agents can now bridge that gap easily.
:::

## Closing Thoughts

The debate on whether programming languages matter seems misguided in some respects.

For certain, aspects like the type system as well as support for static analysis improve agent performance.  Platform capabilities like source generation allow agents to reduce both context in and out.  And having a professionally maintained, secure framework and runtime means that teams reduce exposure to rapid, AI-assisted software exploits.

In this era, I think teams should strongly reconsider .NET and C# as an alternative to Python on the backend for high-volume, production systems, and keep Python for what it does best.

## Read More

If you'd like to see more writing on this, check out:

- [Foundations of Agent Friendly Codebases](https://chrlschn.dev/blog/2026/09/foundations-of-agent-friendly-codebases/)
- [The Unexpected AI Stack: C# + .NET (Part 1; Intro)](https://chrlschn.dev/blog/2026/08/the-unexpected-ai-stack-csharp-dotnet-part-1/)
- [The Unexpected AI Stack: C# + .NET (Part 2; Scaffolding for AI, Aspire, CSharpRepl)](https://chrlschn.dev/blog/2026/08/the-unexpected-ai-stack-csharp-dotnet-part-2/)
- [The Unexpected AI Stack: C# + .NET (Part 3; OpenAPI, Wiring FE-BE, and CSharpRepl Skill)](https://chrlschn.dev/blog/2026/08/the-unexpected-ai-stack-csharp-dotnet-part-3/)
- [The Unexpected AI Stack: C# + .NET (Part 4; Aspire and Testcontainers)](https://chrlschn.dev/blog/2026/08/the-unexpected-ai-stack-csharp-dotnet-part-4/)
- [The Unexpected AI Stack: C# + .NET (Part 5; Instrumentation, Logging, and Telemetry)](https://chrlschn.dev/blog/2026/08/the-unexpected-ai-stack-csharp-dotnet-part-5/)

::: tip *The Unexpected AI Stack*
This series walks through a "clean-room", ground-up setup of a modern .NET codebase optimized for AI to iterate with a fast inner loop.

It is designed to help teams understand each of the technical decisions that go into the scaffolding so that teams understand the underlying reasoning and mechanics instead of a set of mystery skills.
:::

## Ready to Dive In?

If any of this rang true to you, start with [Variables](./basics/variables.md) and see why C# and .NET might be right for your team!
