# Types

A quick overview of the built-in types (see the docs for more details):

|Python|C#|Notes|
|--|--|--|
|`str`|`string`|Python strings are sequences of Unicode code points; C# strings are UTF-16.  Python allows `'` and `"`; C# uses `""` only.|
|`str` (length 1)|`char`|Python has no `char`.  C# `char` is a distinct value type that uses single quotes `''`.|
|`int`|`int`, `long`, `BigInteger`|Python `int` has *arbitrary precision* and never overflows.  The default C# `int` is a 32-bit signed integer ([see the docs](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/integral-numeric-types)).|
|`float`|`double`|Python `float` is a 64-bit IEEE 754 double.  C# `float` is the 32-bit one.|
|`decimal.Decimal`|`decimal`|Base-10 type with fixed precision for money ([see the docs](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/floating-point-numeric-types)).|
|`bool`|`bool`|Python `bool` is a subclass of `int`: `True + True == 2`.|
|`bytes`|`byte[]`|Immutable bytes in Python; C# arrays are mutable.|
|`None`|`null`|See [Nulls](./nulls.md).|
|`tuple[int, str]`|`(int, string)`|See [Tuples](../intermediate/tuples.md).|
|`object`|`object`|Everything is an `object` in both.  C# also has `dynamic`; Python *is* `dynamic` by default.|

- [C# built-in types](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/built-in-types)
- [Python built-in types](https://docs.python.org/3/library/stdtypes.html)
- [Unions and closed hierarchies](./unions-and-closed-hierarchies.md) (new in C# 15)

## Built-in Types

The numeric differences are the ones that bite.

<CodeSplitter>
  <template #left>

```python
print(2**100)
# 1267650600228229401496703205376

print(0.1 + 0.2)  # 0.30000000000000004

from decimal import Decimal
print(Decimal("0.1") + Decimal("0.2"))
# 0.3
```

  </template>
  <template #right>

```csharp
// int.MaxValue + 1 wraps by default
int big = int.MaxValue;
Console.WriteLine(unchecked(big + 1));
// -2147483648

Console.WriteLine(0.1 + 0.2);
// 0.30000000000000004

Console.WriteLine(0.1m + 0.2m); // 0.3
```

  </template>
</CodeSplitter>

::: warning Python integers do not overflow
That is nice until you port an algorithm that *relies* on 32-bit wrapping (hashes, checksums) to Python or the other way around.  In C#, use `checked(...)` when you want the overflow to throw, or [`BigInteger`](https://learn.microsoft.com/en-us/dotnet/api/system.numerics.biginteger) when you want Python's behavior.
:::

## Runtime Types and Pydantic

Here is the biggest difference in the whole guide.  Python annotations are *hints*.  The interpreter does not check them:

```python
def add(a: int, b: int) -> int:
    return a + b

print(add("1", "2"))  # 12
# ty: error[invalid-argument-type]: Expected `int`,
#   found `Literal["1"]`
```

`ty` catches the mistake at check time.  At runtime, Python happily concatenates two strings.  The same is true for a dict full of surprises arriving from a JSON body.

C# retains the type metadata at runtime and the deserializer enforces it at the boundary.  In Python, [Pydantic](https://docs.pydantic.dev/) fills that gap.

<CodeSplitter>
  <template #left>

```python
from pydantic import BaseModel


class Candidate(BaseModel):
    email: str
    yoe: int


Candidate.model_validate(
    {"email": "ada@example.com", "yoe": "ten"}
)
# ValidationError for Candidate
#   yoe: Input should be a valid
#   integer, unable to parse string
```

  </template>
  <template #right>

```csharp
#:property PublishAot=false
using System.Text.Json;

JsonSerializer.Deserialize<Candidate>(
  """{"Email":"a@b.c","Yoe":"ten"}"""
);
// JsonException: The JSON value could
// not be converted to System.Int32.
// Path: $.Yoe

record Candidate(string Email, int Yoe);
```

  </template>
</CodeSplitter>

::: tip Idiomatic Python: validate at the edge, use plain types inside
C# developers tend to make every class a validated type.  In Python, the idiom is:

- `BaseModel` where data **crosses a boundary** (HTTP bodies, config, files, LLM output).
- `@dataclass` (ideally `frozen=True, slots=True`) for internal value objects.
- `TypedDict` only when you must keep a plain `dict` (legacy code, `**kwargs`).

Pydantic also *coerces* in the default "lax" mode: `"10"` becomes `10`, and `"ten"` fails.  Use `strict=True` on the model (or a field) when you want C#-style strictness.
:::

::: info Why this matters for agents
A fast type check is the cheapest feedback loop a coding agent has.  Python gives you that loop only if you annotate everything and run `ty`.  C# gives it to you by default.  See [C# for the AI Age](../csharp-for-the-ai-age.md#the-agentic-inner-loop).
:::

## Aliases and NewType

Both languages let you name a type.  Python's `type` statement (3.12+) creates an alias that the checker treats as the *same* type.  `NewType` creates a *distinct* type for the checker with zero runtime cost, which is the closest cousin of a one-field C# `record struct`.

<CodeSplitter>
  <template #left>

```python
from typing import NewType

type Handlers = dict[str, int]

CandidateId = NewType("CandidateId", int)


def load(candidate_id: CandidateId) -> str:
    return f"candidate {candidate_id}"


load(CandidateId(42))
# load(42)  # ty: invalid-argument-type
```

  </template>
  <template #right>

```csharp
using Handlers = System.Collections.Generic
  .Dictionary<string, int>;

string Load(CandidateId id) =>
  $"candidate {id.Value}";

Load(new CandidateId(42));
// Load(42); // Compile error

readonly record struct CandidateId(int Value);
```

  </template>
</CodeSplitter>
