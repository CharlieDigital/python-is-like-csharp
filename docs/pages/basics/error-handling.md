# Error Handling

Error handling in both languages is mostly congruent (as opposed to Go, for example).  Both follow the `try`-`catch`-`finally` exception handling construct, with different keywords: Python says `try`, `except`, `else`, and `finally`; C# says `try`, `catch`, and `finally`.

Error handling in C# is centered around **exceptions**, which are objects that derive from `System.Exception`.  Python is the same: only objects that derive from `BaseException` can be raised, and `raise "oops"` is a `TypeError`.

The real difference is *philosophical*.  In C#, exceptions are expensive and the idiom is to check first (`TryParse`, `ContainsKey`).  In Python, exceptions are cheap and the idiom is to try first and handle the failure.  We will get to that in [EAFP vs LBYL](#eafp-vs-lbyl).

## Throwing Exceptions

<CodeSplitter>
  <template #left>

```python
raise Exception("Oops!")

# More specific is better
raise ValueError("Oops!")
```

  </template>
  <template #right>

```csharp
throw new Exception("Oops!");

// More specific is better
throw new ArgumentException("Oops!");
```

  </template>
</CodeSplitter>

## Try-Except-Finally

<CodeSplitter>
  <template #left>

```python
try:
    ...  # Work here
except Exception:
    ...  # Handle error here

try:
    ...  # Work here
except Exception as err:
    ...  # Handle error here
else:
    ...  # Only if no exception
finally:
    ...  # Always executed
```

  </template>
  <template #right>

```csharp
try {
  // Work here
} catch {
  // Handle error here
}

try {
  // Work here
} catch (Exception ex) {
  // Handle error here
} finally {
  // Always executed
}
```

  </template>
</CodeSplitter>

The `else` block has no C# equivalent.  It runs only when the `try` block did not raise, which keeps the code under `try` as short as possible so you do not accidentally catch an error from the "success" path.

::: warning Never write a bare `except:`
A bare `except:` (or `except BaseException:`) also swallows `KeyboardInterrupt` and `SystemExit`, so Ctrl-C stops working.  Catch `Exception` at the broadest.  In C#, a bare `catch { }` is more tolerable, though you should still prefer a specific type.
:::

## Exception Types

<CodeSplitter>
  <template #left>

```python
class NotFoundError(Exception):
    def __init__(self, resource: str) -> None:
        super().__init__(f"{resource} not found")
        self.resource = resource
```

  </template>
  <template #right>

```csharp
class NotFoundException : Exception {
  public NotFoundException(string message)
    : base(message) { }
}

// Using a primary constructor (see later docs)
class NotFoundException(
  string message
) : Exception(message) { }
```

  </template>
</CodeSplitter>

::: tip Idiomatic Python: end custom exceptions with `Error`
[PEP 8](https://peps.python.org/pep-0008/#exception-names) names exception classes `NotFoundError`, not `NotFoundException`.  Python's own are `ValueError`, `KeyError`, and `TimeoutError`.  C# names them `...Exception`.
:::

Now we can filter on the type of exception.  The mechanism is similar in both languages: the first matching clause wins, so put the specific ones first.

<CodeSplitter>
  <template #left>

```python
try:
    ...  # Work here
except NotFoundError:
    ...  # Handle NotFoundError
except Exception:
    ...  # Handle all other errors
finally:
    ...  # Always executed
```

  </template>
  <template #right>

```csharp
try {
  // Work here
} catch (NotFoundException) {
  // Handle NotFoundException
} catch (Exception) {
  // Handle all generic exceptions
} finally {
  // Always executed
}
```

  </template>
</CodeSplitter>

C# can also filter with a condition, using a [`when` exception filter](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/keywords/when).  Python has no equivalent; catch the type, then `raise` again if the condition does not hold:

<CodeSplitter>
  <template #left>

```python
try:
    ...
except httpx.HTTPStatusError as err:
    if err.response.status_code != 404:
        raise
    ...  # Handle only 404
```

  </template>
  <template #right>

```csharp
try {
  // Work here
} catch (HttpRequestException e)
  when (e.StatusCode == HttpStatusCode.NotFound) {
  // Handle only 404
}
```

  </template>
</CodeSplitter>

## Best Practices

### Rethrowing

<CodeSplitter>
  <template #left>

```python{5,10}
try:
    ...  # Work here
except Exception:
    # 👇 Bare `raise` keeps the traceback
    raise
finally:
    ...  # Always executed

# Wrap and chain with `from`
raise ConfigError("Bad port") from err
```

  </template>
  <template #right>

```csharp{5,11}
try {
  // Work here
} catch (Exception) {
  // 👇 NOTE that this DOES NOT use `throw ex;`
  throw;
} finally {
  // Always executed
}

// Wrap and chain with the inner exception
throw new ConfigException("Bad port", ex);
```

  </template>
</CodeSplitter>

::: warning
In C#, `catch (Exception ex) { throw; }` is not the same as `catch (Exception ex) { throw ex; }`.  In the former, the stack trace is maintained.  In the latter, the stack trace will be reset.  Prefer the former versus the latter!

Python's bare `raise` is the safe form.  `raise err` also works, but it adds a line to the traceback.  Use `raise ... from err` when you wrap an error in a different type; Python records it as `__cause__`, the way C# records `InnerException`.
:::

### EAFP vs LBYL

Python programmers say **EAFP**: *easier to ask forgiveness than permission*.  Try the operation and handle the failure.  C# programmers say **LBYL**: *look before you leap*.  Check the condition first, because exceptions in .NET are slow when thrown often.

<CodeSplitter>
  <template #left>

```python
# LBYL: not idiomatic Python
if "age" in row and row["age"].isdigit():
    age = int(row["age"])
else:
    age = None

# EAFP: idiomatic Python
try:
    age = int(row["age"])
except (KeyError, ValueError):
    age = None
```

  </template>
  <template #right>

```csharp
// LBYL: idiomatic C#
if (
  row.TryGetValue("age", out var text) &&
  int.TryParse(text, out var age)
) {
  // Use age
}

// EAFP: avoid; exceptions are costly
try {
  var age2 = int.Parse(row["age"]);
} catch (Exception) { }
```

  </template>
</CodeSplitter>

::: tip Idiomatic Python: prefer EAFP, and keep the `try` small
EAFP also avoids race conditions.  `if path.exists(): open(path)` can fail if another process deletes the file in between; `try: open(path)` cannot.  Keep the `try` body to the one line that can fail and catch the narrowest exception.
:::

### `with` vs `using`

Python's `with` statement (a *context manager*) is the cousin of C#'s `using`, and it also takes the place of many `try`-`finally` blocks:

<CodeSplitter>
  <template #left>

```python
with open("data.txt") as handle:
    text = handle.read()

# Dispose is automatic, even on error
```

  </template>
  <template #right>

```csharp
using var reader = new StreamReader("data.txt");
var text = reader.ReadToEnd();

// Dispose is automatic, even on error
```

  </template>
</CodeSplitter>

### Exception Groups

When several tasks fail at once, Python 3.11+ raises an [`ExceptionGroup`](https://docs.python.org/3/library/exceptions.html#exception-groups) and you catch members with `except*`.  C# uses `AggregateException` for the same case.

<CodeSplitter>
  <template #left>

```python
try:
    async with asyncio.TaskGroup() as tg:
        tg.create_task(job_a())
        tg.create_task(job_b())
except* ValueError as group:
    print(len(group.exceptions))
```

  </template>
  <template #right>

```csharp
try {
  await Task.WhenAll(JobA(), JobB());
} catch {
  // `await` unwraps and throws the first;
  // inspect the Task for all of them
}
```

  </template>
</CodeSplitter>

See [Async/Await](./async-await.md) for more on tasks and errors.
