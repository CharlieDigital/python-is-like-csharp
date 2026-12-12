# Functions

Functions are **first-class citizens** in both Python and C#: you can assign them to variables, pass them as arguments, and return them from other functions.  In Python, a function is a plain object created by `def` (or `lambda`), and it carries its own `__name__`, `__doc__`, and defaults around with it.  C# gets the same flexibility through **delegates** and **lambda expressions** (`Func<int, int, int> add = (a, b) => a + b;`), but the compiler wants an explicit delegate type like `Func<T>` or `Action<T>` for every function reference.

Both languages support **closures**, where an inner function captures variables from the surrounding scope.  In Python, closures show up in decorators, callbacks, and factory functions.  In C#, lambdas and local functions (`void Local() { }`) capture outer variables and are everywhere in LINQ, event handling, and async code.  The typed Python equivalent of `Func<T>` is `Callable[..., T]`, and a type checker like `ty` will check the arguments and return type the same way the C# compiler does.

The syntax differences are small, but Python has a few sharp edges (mutable defaults, one-expression lambdas) that C# developers should know up front.

## Basics

<CodeSplitter>
  <template #left>

```python{2-5}
def fn(
    name: str,  # Required
    notify: Callable[[], None],  # Function
    affiliation: str = "unaffiliated",
    nick_name: str | None = None,  # Optional
) -> None:
    x = "1"
    y = "2"

    # Local function
    def fx() -> None:
        print(f"x = {x}")

    # Local function
    def fy() -> None:
        print(f"y = {y}")

    fx()  # "x = 1"
    fy()  # "y = 2"
```

  </template>
  <template #right>

```csharp{2-5}
void Fn(
  string name, // Required
  Action notify, // Function
  string affiliation = "unaffiliated",
  string? nickName = null // Optional
) {
  var x = "1";
  var y = "2";

  // Local function
  void Fx() {
    Console.WriteLine($"x = {x}");
  }

  // Local function
  void Fy() {
    Console.WriteLine($"y = {y}");
  }

  Fx(); // "x = 1"
  Fy(); // "y = 2"
}
```

  </template>
</CodeSplitter>

(`Callable` comes from `collections.abc`; more on that [below](#function-type).)  Both languages require optional parameters to come *after* the required ones, which is why `notify` sits above `affiliation` in both examples.  Python spells "optional" as `str | None = None`; C# spells it `string? nickName = null`.

::: info Closures can read, but not rebind
A Python closure can read a captured variable freely, but assigning to it creates a new local.  Use `nonlocal` to rebind the outer one:

```python
def make_counter() -> Callable[[], int]:
    count = 0

    def increment() -> int:
        nonlocal count  # 👈 Without this: UnboundLocalError
        count += 1
        return count

    return increment
```

A C# lambda or local function can modify captured variables directly, no keyword needed.
:::

## Lambda Expressions

<CodeSplitter>
  <template #left>

```python{4,7}
contacts = ["Allie", "Stella", "Carson"]

# Lambda expression: ONE expression only
by_len = sorted(contacts, key=lambda c: len(c))

# No ForEach: a plain loop is idiomatic
for contact in contacts:
    print(contact)
```

  </template>
  <template #right>

```csharp{9,11}
using System.Collections.Generic;
using System.Linq;

var contacts = new List<string> {
  "Allie", "Stella", "Carson"
};

// Lambda expression
var byLen = contacts.OrderBy(c => c.Length);

contacts.ForEach(c => Console.WriteLine(c));
```

  </template>
</CodeSplitter>

::: tip
Here we get a first taste of .NET's LINQ (Language Integrated Query), which is where lambdas really earn their keep.  We'll dig into it in [LINQ](../intermediate/linq.md).
:::

::: tip Idiomatic Python: pass the function, not a lambda wrapper
`lambda c: len(c)` is just `len` with extra steps.  When a function already has the right shape, pass it directly: `sorted(contacts, key=len)`.  Linters like `ruff` will nudge you toward this.
:::

### Multi-Statement Lambdas

A C# lambda can have a block body with as many statements as you like.  A Python `lambda` is limited to a ***single expression*** by language design: no statements, no assignments, no `return`.  When you need more, the idiomatic answer is a nested `def`.

<CodeSplitter>
  <template #left>

```python{4-6}
def make_normalizer(
    prefix: str,
) -> Callable[[str], str]:
    def normalize(name: str) -> str:
        cleaned = name.strip().upper()
        return f"{prefix}{cleaned}"

    return normalize

fn = make_normalizer("contact:")
print(fn("  ada lovelace "))
# contact:ADA LOVELACE
```

  </template>
  <template #right>

```csharp{4-7}
Func<string, string> MakeNormalizer(
  string prefix
) {
  return name => {
    var cleaned = name.Trim().ToUpper();
    return $"{prefix}{cleaned}";
  };
}

var fn = MakeNormalizer("contact:");
Console.WriteLine(fn("  ada lovelace "));
// contact:ADA LOVELACE
```

  </template>
</CodeSplitter>

::: tip Don't assign a lambda to a name
`square = lambda n: n * n` works, but `ruff` flags it (`E731`) and so should code review.  If it needs a name, it deserves a `def`: you get a real function name in tracebacks and a place for type annotations.
:::

## Default Parameter Values

<CodeSplitter>
  <template #left>

```python
def hello(name: str = "(no name)") -> None:
    print(f"Hello, {name}")

hello()  # "Hello, (no name)"
hello("Carl")  # "Hello, Carl"
```

  </template>
  <template #right>

```csharp
void Hello(string name = "(no name)") {
  Console.WriteLine($"Hello, {name}");
}

Hello(); // "Hello, (no name)"
Hello("Carl"); // "Hello, Carl"
```

  </template>
</CodeSplitter>

So far, identical.  Here's where Python bites.

::: warning The mutable default argument trap
In C#, a default value is a compile-time constant that gets baked into the call site, so you can't default to a `new List<string>()`.  In Python, the default is evaluated **once, when `def` runs**, and that single object is shared by every call:

```python{1,5,6}
def add(name: str, items: list[str] = []) -> list[str]:
    items.append(name)
    return items

add("Tomi")    # ['Tomi']
add("Rascal")  # ['Tomi', 'Rascal']  👈 Surprise!
```

The fix is to default to `None` and build the list inside the function:

```python{4-5}
def add(
    name: str, items: list[str] | None = None
) -> list[str]:
    if items is None:
        items = []
    items.append(name)
    return items
```

`ruff` catches this one for you (`B006`), so keep the `B` rules on.
:::

## Passing Named Parameters

Unlike JavaScript, there's nothing to destructure here.  Python and C# both let you pass any parameter by name, in any order.

<CodeSplitter>
  <template #left>

```python{8}
def hello(
    first_name: str,
    last_name: str,
) -> None:
    print(f"Hello, {first_name} {last_name}")

# Pass in any order
hello(last_name="Lee", first_name="Amy")
```

  </template>
  <template #right>

```csharp{11}
void Hello(
  string firstName,
  string lastName
) {
  Console.WriteLine(
    $"Hello, {firstName} {lastName}"
  );
}

// Pass in any order
Hello(lastName: "Lee", firstName: "Amy");
```

  </template>
</CodeSplitter>

Python goes one step further and lets the function author *require* names (or forbid them) with two markers in the signature.

```python{3,11}
# Everything after `*` MUST be passed by name
def connect(
    host: str, *, port: int = 5432, timeout: float = 5.0
) -> str:
    return f"{host}:{port} (timeout={timeout})"

connect("localhost", port=6543)  # ✅
connect("localhost", 6543)  # ❌ TypeError

# Everything before `/` MUST be passed by position
def clamp(value: int, /, low: int = 0, high: int = 10) -> int:
    return max(low, min(value, high))
```

::: tip Use keyword-only parameters for flags
A call like `connect("localhost", 6543, 2.5, True)` is unreadable.  Putting a `*` before the optional parameters forces callers to write `connect("localhost", port=6543, timeout=2.5)`.  It's the closest Python gets to the call-site clarity that C# developers get from named arguments by convention.
:::

## Unbounded Parameters

<CodeSplitter>
  <template #left>

```python{1,9}
def fn(*args: str) -> None:
    for arg in args:
        print(arg, end="")

fn("a", "b", "c")
# abc

letters = ["x", "y", "z"]
fn(*letters)  # Spread a list into args
# xyz
```

  </template>
  <template #right>

```csharp{1,11}
void Fn(params string[] args) {
  foreach (var arg in args) {
    Console.Write(arg);
  }
}

Fn("a", "b", "c");
// abc

string[] letters = ["x", "y", "z"];
Fn(letters); // Arrays pass straight in
// xyz
```

  </template>
</CodeSplitter>

::: tip
C# 13 [has some nifty improvements](https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-13#params-collections) around `params` collections, so `params ReadOnlySpan<string>` and `params IEnumerable<string>` work too.
:::

`*args` collects extra *positional* arguments into a tuple.  Python also has `**kwargs`, which collects extra *keyword* arguments into a `dict`:

```python
def tag(name: str, **attrs: str) -> str:
    pairs = " ".join(f'{k}="{v}"' for k, v in attrs.items())
    return f"<{name} {pairs}>"

tag("a", href="https://example.com", rel="noopener")
# <a href="https://example.com" rel="noopener">
```

C# has no equivalent: the compiler needs to know every parameter name ahead of time.  You'd take an `IDictionary<string, string>` or, better, a small `record` for the options.

::: tip Idiomatic Python: type your `**kwargs` sparingly
`**kwargs: str` says *every* extra argument is a string, which is rarely true.  If the keys are known, write real parameters (or a `TypedDict` with `Unpack`).  Keep `**kwargs` for pass-through wrappers and decorators, where you forward everything to another function.
:::

## Function Type

Like JavaScript, Python functions are first-class objects.  C# represents them with two families of system types, and Python uses a single one, `Callable`:

|Shape|C#|Python|
|--|--|--|
|**No args, no result**|`Action`|`Callable[[], None]`|
|**One arg, no result**|`Action<string>`|`Callable[[str], None]`|
|**No args, returns `T`**|`Func<T>`|`Callable[[], T]`|
|**Two args, returns `R`**|`Func<A, B, R>`|`Callable[[A, B], R]`|
|**Any args (escape hatch)**|`Delegate`|`Callable[..., Any]`|

Therefore, we can freely pass functions around, and lambda closures behave much like they do in C# (with some edge cases in .NET because of the multi-threaded runtime).

<CodeSplitter>
  <template #left>

```python{2}
# Return a function
def make_logger() -> Callable[[], None]:
    def log() -> None:
        print("Here")

    return log

make_logger()()  # "Here"
```

  </template>
  <template #right>

```csharp{2}
// Return a function
Action MakeLogger() {
  return () => {
    Console.WriteLine("Here");
  };
}

MakeLogger()(); // "Here"
```

  </template>
</CodeSplitter>

<CodeSplitter>
  <template #left>

```python{3}
# Accept a function
def apply(
    label: str, fx: Callable[[str], str]
) -> str:
    return fx(label)

print(apply("Steve", lambda n: f"Hello, {n}"))
# Hello, Steve
```

  </template>
  <template #right>

```csharp{3}
// Accept a function
string Apply(
  string label, Func<string, string> fx
) {
  return fx(label);
}

Console.WriteLine(
  Apply("Steve", n => $"Hello, {n}")
); // Hello, Steve
```

  </template>
</CodeSplitter>

Generic functions (see [Generics](./generics.md)) work with `Callable` too.  With PEP 695 syntax, the type checker keeps the types straight:

```python
def twice[T](fx: Callable[[T], T], value: T) -> T:
    return fx(fx(value))

def double(n: int) -> int:
    return n * 2

twice(double, 5)  # 20 (ty infers `int`)
```

::: info `Callable` lives in `collections.abc`
Import it with `from collections.abc import Callable`.  The old `typing.Callable` still works but is deprecated.  The same goes for `Sequence`, `Iterable`, and friends.
:::

## Run the Examples

Each snippet on this page has a runnable script in the repo.  You need Python 3.15 and `uv` (see [Getting Started](../getting-started.md)):

|File|What it shows|
|--|--|
|[`basics.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/functions/basics.py)|Required, default, and optional parameters; local functions|
|[`lambdas.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/functions/lambdas.py)|`lambda`, nested `def`, and `nonlocal` closures|
|[`default_params.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/functions/default_params.py)|Defaults and the mutable default trap|
|[`keyword_args.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/functions/keyword_args.py)|Named, keyword-only (`*`), and positional-only (`/`)|
|[`args_kwargs.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/functions/args_kwargs.py)|`*args` and `**kwargs` versus `params`|
|[`function_types.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/functions/function_types.py)|`Callable`, returning and accepting functions|

```shell
uv run python src/python/scripts/basics/functions/basics.py
```

The C# side lives in [`src/csharp/fileapps/basics/functions/`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/csharp/fileapps/basics/functions) (`dotnet run <file>.cs` with the .NET 11 SDK).
