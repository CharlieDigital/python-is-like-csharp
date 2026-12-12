# Async/Await

Python and C# use `async` and `await` to express work that can pause while an I/O operation completes. In Python, calling an `async def` function creates a coroutine; `asyncio.run` starts an event loop to run it, and `TaskGroup` can manage related concurrent tasks. A typical event loop runs tasks cooperatively on one thread: a task must yield control before another can run.

Blocking I/O or CPU-heavy work inside a coroutine holds up that loop. Use an async library for I/O, or move blocking work to a thread or process as appropriate. The GIL limits parallel Python bytecode execution in standard CPython builds; free-threaded builds change that constraint, but they do not make a single event loop run its tasks in parallel.

C# async methods commonly return `Task` or `ValueTask`. Their continuations can run on the multi-threaded .NET ThreadPool, although async I/O does not require a thread to wait for completion.

::: warning Runtime Async
.NET 11 includes [Runtime Async](https://learn.microsoft.com/en-us/dotnet/core/whats-new/dotnet-11/runtime#runtime-async), a runtime-managed approach to async execution. Check the linked documentation for its availability and project settings.
:::

## Basics

<CodeSplitter>
  <template #left>

```python{1,2}
async def fetch_profiles() -> list[str]:
    return await service.get_profiles()

profiles = await fetch_profiles()
```

  </template>
  <template #right>

```csharp{1,2}
async Task<List<string>> FetchProfilesAsync() {
  return await service.GetProfilesAsync();
}

var profiles = await FetchProfilesAsync();
```

  </template>
</CodeSplitter>

The examples assume an asynchronous service and an async caller. Python's return annotation names the *result* type, `list[str]`. C# declares the returned `Task<List<string>>`.

Calling a Python `async def` creates a coroutine object; its body does not start until it is awaited or scheduled as a task. Calling a C# async method normally runs its body synchronously until it reaches an incomplete await.

At a Python program's entry point, `asyncio.run(main())` creates and manages an event loop. Inside a running loop, use `await` instead of calling `asyncio.run` again.

::: tip Naming in C#
The `Async` suffix is a convention, not a language requirement. It tells the caller that the method returns an awaitable task.
:::

### Task and ValueTask

`Task` represents an operation without a result, while `Task<T>` carries a result. C# also offers `ValueTask<T>` for particular performance-sensitive APIs that often complete synchronously. Prefer `Task<T>` unless measurement and the API's contract justify the extra restrictions of `ValueTask<T>`.

::: warning Runtime async is a preview feature
[Runtime async in .NET 11](https://learn.microsoft.com/en-us/dotnet/core/whats-new/dotnet-11/runtime#runtime-async) moves some async state-machine work into the runtime and can improve stack traces. It is an opt-in preview: set `<Features>runtime-async=on</Features>` in the project file before trying it.
:::

## Concurrency

Start independent operations together when neither needs the other's result. Here each operation produces the same kind of result, so C#'s `WhenAll` returns an array of results in input order.

<CodeSplitter>
  <template #left>

```python{2-4}
async def load() -> tuple[str, str]:
    ada, alan = await asyncio.gather(
        fetch("Ada"), fetch("Alan")
    )
    return ada, alan
```

  </template>
  <template #right>

```csharp{2-4}
async Task<string[]> LoadAsync() {
  return await Task.WhenAll(
    FetchAsync("Ada"), FetchAsync("Alan")
  );
}
```

  </template>
</CodeSplitter>

`gather` schedules coroutine arguments and returns results in argument order. `Task.WhenAll` waits for all supplied tasks. With different result types, C# can start each task, await `Task.WhenAll`, and then await each task for its typed result. A tuple of tasks is not directly awaitable without a custom extension.

### Task Groups and Errors

Python's `TaskGroup` gives related tasks a shared lifetime. If one fails with a non-cancellation exception, the group cancels its remaining tasks, waits for them, and raises an exception group.

```python
async with asyncio.TaskGroup() as group:
    ada = group.create_task(fetch("Ada"))
    alan = group.create_task(fetch("Alan"))

print(ada.result(), alan.result())
```

By contrast, the default `asyncio.gather` propagates the first exception to its caller without automatically cancelling the other awaitables. `Task.WhenAll` completes after all supplied tasks finish; it does not cancel sibling tasks by itself. Pass and manage a `CancellationToken` when C# operations need coordinated cancellation.

::: tip Idiomatic Python: use a task group for a shared lifetime
When sibling operations belong to one request, `TaskGroup` makes their lifetime explicit. Do not create tasks and forget them: retain them and handle their results or errors.
:::

## Concurrency and Parallelism

Think of a waiter who sends an order to the kitchen and serves another table while it cooks. That is concurrency: several jobs make progress while one waits. Multiple waiters can also work at the same time; that is parallelism.

An asyncio event loop normally runs callbacks and coroutine steps on one thread. A coroutine that performs blocking work without yielding holds up the other tasks on that loop. `await` itself does not make CPU-heavy code parallel.

.NET can run work across thread-pool threads, but an asynchronous I/O operation does not need to occupy a thread while it waits. Continuations may run on different threads depending on the context. Protect shared mutable state when concurrent code can access it from multiple threads; .NET provides `Interlocked` and concurrent collections for common cases.

### Blocking and the GIL

Use `await asyncio.to_thread(blocking_io)` for blocking I/O that has no async API. On conventional CPython builds, the GIL generally prevents multiple threads from executing Python bytecode in parallel. Processes can run CPU-bound Python work on multiple cores, and native extensions may release the GIL.

Free-threaded CPython builds can run Python threads in parallel, but they are a distinct deployment choice and libraries may have their own compatibility requirements. Do not assume that every Python installation is free-threaded.

::: info Keep I/O async all the way
Call an async I/O API directly when one is available. Wrapping an already asynchronous .NET call in `Task.Run` adds scheduling work without making the I/O faster.
:::

### Cancellation

Cancellation is cooperative in both ecosystems. Python tasks receive `CancelledError` at an await point; cleanup belongs in `finally`, and caught cancellation should normally be re-raised. In C#, pass a `CancellationToken` through APIs that support it.

## Run the Examples

The scripts in [`src/python/scripts/basics/async_await/`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/python/scripts/basics/async_await) cover the event loop, concurrent work, task group errors, and threads and processes.

```shell
uv run python src/python/scripts/basics/async_await/basics.py
uv run python src/python/scripts/basics/async_await/concurrency.py
uv run python src/python/scripts/basics/async_await/task_group_errors.py
uv run python src/python/scripts/basics/async_await/threads_and_processes.py
```

For more on .NET async practices, see [David Fowler's async guidance](https://github.com/davidfowl/AspNetCoreDiagnosticScenarios/blob/master/AsyncGuidance.md).
