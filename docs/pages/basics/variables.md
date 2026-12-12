# Variables

In Python, variables are *names* that point at objects.  There is no declaration keyword: you assign and the name exists.  Types belong to the objects, not the names, so `x = 1` followed by `x = "one"` is legal at runtime.  Type annotations (`x: int = 1`) are optional, the interpreter ignores them, and a separate checker like [`ty`](https://docs.astral.sh/ty/) reads them.

C#, on the other hand, is a statically typed language where variable types are enforced at compile time *and runtime*.  Variables are typically declared with explicit types (`int x = 1;`).  C# also supports type inference with `var` (`var x = 1;`), where the compiler infers the type but does not allow reassignment to a different type.

::: tip Note on this guide
Every Python example in this guide is annotated and checked with `ty`, and every one is runnable from [`src/python/scripts/`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/python/scripts).  Treat annotated Python as the apples-to-apples comparison to C#.
:::

## Inferred Types

<CodeSplitter>
  <template #left>

```python
x = 1  # Inferred as int

# Legal at runtime; ty only flags
# it when the name is annotated
x = "one"
```

  </template>
  <template #right>

```csharp
var x = 1;  // Block scope

// x = "one";  // Compile error
```

  </template>
</CodeSplitter>

A bare `x = 1` gives `ty` an *inferred* type and it will let you widen it later.  Add an annotation and the name is pinned:

```python
x: int = 1
x = "one"
# error[invalid-assignment]: Object of type
#   `Literal["one"]` is not assignable to `int`
```

## Explicit Types

<CodeSplitter>
  <template #left>

```python
# Primitives
x: int = 1
y: str = ""

# Reference types
names: list[str] = []
ages: dict[str, int] = {}
```

  </template>
  <template #right>

```csharp
// Primitives
int x = 1;
string y = "";

// Reference types
List<string> names = [];
Dictionary<string, int> ages = new();
```

  </template>
</CodeSplitter>

## Constants and Immutability

<CodeSplitter>
  <template #left>

```python
from typing import Final

MAX_RETRIES: Final = 3

# MAX_RETRIES = 4
# error[invalid-assignment]
```

  </template>
  <template #right>

```csharp
const int MaxRetries = 3;

// Compiler "inlined"
// MaxRetries = 4; // Compile error
```

  </template>
</CodeSplitter>

::: warning `Final` is a promise to the type checker
`Final` is erased at runtime.  Nothing stops `MAX_RETRIES = 4` from executing if you skip `ty`.  C# `const` is enforced by the compiler *and* inlined into the IL, though [it is not the same as JS `const` either](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/keywords/const).
:::

For immutable *objects*, Python and C# both have a one-liner.  Python uses a frozen dataclass (or Pydantic `frozen=True`); C# uses a `record` (see [Classes and Types](./classes.md#record-classes)).

<CodeSplitter>
  <template #left>

```python
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Candidate:
    name: str
    yoe: int


ada = Candidate("Ada Lovelace", 10)
# ada.yoe = 11  # FrozenInstanceError

senior = replace(ada, yoe=11)
```

  </template>
  <template #right>

```csharp
record Candidate(string Name, int Yoe);

var ada = new Candidate("Ada Lovelace", 10);
// ada.Yoe = 11; // Compile error

var senior = ada with { Yoe = 11 };
```

  </template>
</CodeSplitter>

## Generic Types

<CodeSplitter>
  <template #left>

```python
@dataclass
class Result[T]:
    value: T


x: Result[User] = get_user()
```

  </template>
  <template #right>

```csharp
record Result<T>(T Value);

Result<User> x = GetUser();
```

  </template>
</CodeSplitter>

::: tip Idiomatic Python: PEP 695 generics
Python 3.12+ lets you write `class Result[T]:` and `def first[T](items: list[T]) -> T:`.  Do not reach for `TypeVar("T")` in new Python 3.15 code.  See [Generics](./generics.md).
:::

## Collection Initialization

<CodeSplitter>
  <template #left>

```python
x = ["Bird", "Cat", "Dog"]
y = [*x]  # Or x.copy()
```

  </template>
  <template #right>

```csharp
string[] x = ["Bird", "Cat", "Dog"];
string[] y = [..x];
```

  </template>
</CodeSplitter>

In C# 15, collection expressions can also take constructor arguments with `with(...)`; see [Collections](./collections.md#lists) for examples.

## Scope

Python scopes are *function* scopes (plus module and class).  There are no block scopes, so a name bound inside an `if` or `for` is alive afterwards.  C# scopes are block scopes.

<CodeSplitter>
  <template #left>

```python
for i in range(3):
    last = i

print(last)  # 2
print(i)  # 2

if True:
    inner = "visible"

print(inner)  # visible
```

  </template>
  <template #right>

```csharp
for (var i = 0; i < 3; i++) {
  var last = i;
}

// Console.WriteLine(last);
// Compile error: out of scope

if (true) {
  var inner = "hidden";
}
```

  </template>
</CodeSplitter>

::: warning The loop variable leaks
In Python, a loop variable outlives its loop.  That is occasionally handy and often a bug source.  If a name should not escape, wrap the work in a small function.
:::

## Naming

Python follows [PEP 8](https://peps.python.org/pep-0008/) and `ruff` enforces it.  C# follows the [.NET naming guidelines](https://learn.microsoft.com/en-us/dotnet/standard/design-guidelines/naming-guidelines).

|Kind|Python|C#|
|--|--|--|
|Local variables, parameters|`snake_case`|`camelCase`|
|Functions and methods|`snake_case`|`PascalCase`|
|Classes, records, enums|`PascalCase`|`PascalCase`|
|Constants|`UPPER_SNAKE_CASE`|`PascalCase`|
|Private members|`_leading_underscore`|`_camelCase`|
|Modules and files|`snake_case.py`|`PascalCase.cs`|

::: tip Idiomatic Python: do not carry `camelCase` over
It is tempting to write `maxRetries` in Python because you just typed it in C#.  Do not.  `ruff` flags it when you enable the `N` (pep8-naming) rules, and every Python reader will notice.  Pydantic can still *serialize* to `camelCase` for your JSON API with an alias generator while your Python stays `snake_case`.
:::

::: info Why are there two blank lines between Python classes?
If you're coming from C#, the double blank lines before top-level `class` and `def` definitions look unusual.  They aren't significant to Python's parser (only indentation defines blocks), so one blank line runs identically.  They come from [PEP 8's blank-line rules](https://peps.python.org/pep-0008/#blank-lines), which `ruff format` enforces automatically: **two** blank lines around top-level classes and functions, **one** blank line between methods inside a class.  With no closing `}`, that extra line lets your eye separate a new top-level symbol from the next method in a class.
:::
