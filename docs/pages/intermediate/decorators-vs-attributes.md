# Decorators vs Attributes

Python decorators and C# attributes look like close relatives. Both sit above a declaration, and frameworks use both to describe routes, tests, and models. Their behavior is quite different.

A Python decorator is a callable. Python calls it when the decorated function or class is defined, then binds the returned object to the original name. It can return the same object, wrap it, or replace it entirely.

A C# attribute records metadata on a declaration. The attribute itself does not wrap a method or intercept a call. A compiler, analyzer, source generator, framework, or reflection code must interpret it.

## Wrapping a Function

Let's trace a function call. The Python example is also in the [runnable script](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/intermediate/decorators_vs_attributes/demo.py).

<CodeSplitter>
  <template #left>

```python
from collections.abc import Callable
from functools import wraps

def traced[**P, R](
    fn: Callable[P, R],
) -> Callable[P, R]:
    @wraps(fn)
    def wrapper(
        *args: P.args,
        **kwargs: P.kwargs,
    ) -> R:
        print("Calling function")
        return fn(*args, **kwargs)
    return wrapper

@traced
def greet(name: str) -> str:
    return f"Hello, {name}"

print(greet("Ada"))
```

  </template>
  <template #right>

```csharp
[AttributeUsage(AttributeTargets.Method)]
class TracedAttribute : Attribute { }

class Greetings {
  [Traced]
  public string Greet(string name) =>
    $"Hello, {name}";
}

var greetings = new Greetings();
Console.WriteLine(greetings.Greet("Ada"));
```

  </template>
</CodeSplitter>

Calling Python's `greet("Ada")` prints the trace and returns the greeting. The C# call only returns the greeting: adding `[Traced]` alone does not print anything. We need an explicit interceptor, proxy, generator, or other code that understands the attribute to add tracing.

Python evaluates `@traced` at definition time. Each later call executes the wrapper. `P` retains the decorated function's parameter types, and `R` retains its return type. `functools.wraps` copies metadata such as the name and adds `__wrapped__` for introspection.

::: tip Prefer a decorator only when it helps
Python does not need an attribute to mark every function. For one caller, a direct function call or a context manager is often easier to follow. Use a decorator when the behavior belongs around several functions or a framework expects one.
:::

## What the Syntax Does

The decorator syntax is shorthand for a reassignment. This is why a decorator can change what the name refers to.

<CodeSplitter>
  <template #left>

```python
def greet(name: str) -> str:
    return f"Hello, {name}"

greet = traced(greet)
```

  </template>
  <template #right>

```csharp
[Obsolete("Use Greet instead")]
public string Hello(string name) =>
  $"Hello, {name}";
```

  </template>
</CodeSplitter>

The C# compiler recognizes `Obsolete` and can warn callers. Other attributes are meaningful only to a particular library. Neither case means that the attribute is a Python-style wrapper.

A decorator expression runs each time execution reaches the definition. For a module-level function, that normally happens during import. Avoid expensive side effects in decorators unless that timing is intentional.

## Registration

A decorator can register a class and return it unchanged. This is useful for a plugin registry, though explicit registration may be easier to trace in a small application.

<CodeSplitter>
  <template #left>

```python
registry: list[type] = []

def register[T: type](cls: T) -> T:
    registry.append(cls)
    return cls

@register
class AppModule:
    pass

print(registry[0].__name__)
```

  </template>
  <template #right>

```csharp
using System.Reflection;

[AttributeUsage(AttributeTargets.Class)]
class ModuleAttribute : Attribute { }

[Module]
class AppModule { }

var modules = Assembly
  .GetExecutingAssembly()
  .GetTypes()
  .Where(t => t.IsDefined(
    typeof(ModuleAttribute), false));
```

  </template>
</CodeSplitter>

The Python class enters the registry as the module executes. On the C# side, the attribute makes the class discoverable, but the reflection query does the work. Reflection has startup and trimming implications; for a fixed set of modules, explicit registration can be simpler on both sides.

## Decorator Factories and Arguments

A decorator factory receives configuration and returns the actual decorator. The expression `@repeat(2)` first calls `repeat(2)`, then applies its result to the function.

<CodeSplitter>
  <template #left>

```python
from collections.abc import Callable

def repeat(count: int):
    def decorate(fn: Callable[[], None]):
        def wrapper() -> None:
            for _ in range(count):
                fn()
        return wrapper
    return decorate

@repeat(2)
def hello() -> None:
    print("Hello")
```

  </template>
  <template #right>

```csharp
[AttributeUsage(AttributeTargets.Method)]
class RepeatAttribute(int count)
  : Attribute {
  public int Count { get; } = count;
}

[Repeat(2)]
public void Hello() {
  Console.WriteLine("Hello");
}
```

  </template>
</CodeSplitter>

Calling Python's `hello()` prints twice. The C# attribute stores a count; a consumer must read it and decide what to do. An attribute constructor can run when an attribute instance is materialized through reflection, but ordinary calls to `Hello` do not invoke it.

For production decorators, add `@wraps` to preserve metadata, as in the first example. If the decorated function accepts arguments, preserve its signature with `ParamSpec` as well.

## Ordering

Python applies stacked decorators from the bottom up. In the example below, the result is `outer(inner(work))`; calls then enter `outer` before `inner`.

```python
@outer
@inner
def work() -> None:
    pass
```

Ordering can change behavior. For instance, a cache outside a tracing wrapper may skip tracing on cache hits. Test the combination you deploy, especially when decorators change signatures or return types.

C# attributes can be listed together, but do not assume their textual order defines an execution pipeline. The framework consuming them defines any ordering rules.

## Common Uses

Python uses decorators for `@property`, `@dataclass`, `@pytest.fixture`, and framework route registration. They do not all wrap calls: `@dataclass`, for example, modifies a class, and a route decorator can register a function while returning it unchanged.

C# attributes include `[Obsolete]`, `[JsonPropertyName]`, and test framework markers. Their effects come from the compiler or the library that reads them. Framework filters and middleware can add behavior around calls, but those are separate mechanisms from attribute metadata.

::: info Async functions need async wrappers
A synchronous wrapper that returns a coroutine does not await it. For an `async def` function, use an `async def` wrapper and `await` the wrapped call when the wrapper needs to observe its result or exceptions.
:::

Read the framework's contract before writing a decorator or attribute consumer. Registration timing, object lifetime, and ordering all affect the result.
