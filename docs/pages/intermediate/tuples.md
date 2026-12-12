# Tuples

Tuples in both C# and Python group several values of different types into one object, and both let you unpack them in a single statement.  The details are different.

A Python `tuple` is a real built-in type: an **immutable**, fixed-length sequence.  You type it with `tuple[str, int]` (a pair), and the type checker (`ty`) enforces each position.  Because it is immutable and hashable (when its items are), a tuple works as a `dict` key or a `set` member.

A C# tuple is a `ValueTuple`, a **struct** with optional **names** for each item (`var me = (Name: "Ada", Age: 36);`).  Names exist only at compile time, but they make code much easier to read.  Python's answer to named items is [`typing.NamedTuple`](https://docs.python.org/3/library/typing.html#typing.NamedTuple).

::: tip Idiomatic Python: which one should you pick?
- **`tuple[A, B]`**: return two or three obvious values and unpack them immediately (like `divmod()` or `enumerate()` do).
- **`NamedTuple`**: a small, immutable record that should still behave like a tuple (unpackable, hashable, cheap).
- **`@dataclass(frozen=True)` or a Pydantic `BaseModel`**: you want methods, defaults, validation, or you expect the shape to grow.  This is the closest match to a C# `record`.
:::

## Basics

As in C#, tuples let you return a set of values without creating a `class` or `record`.

<CodeSplitter>
  <template #left>

```python
from enum import StrEnum

class Position(StrEnum):
    FRONTEND = "frontend"
    BACKEND = "backend"
    DATABASE = "database"
    INFRA = "infra"

# Tuple as return type 👇
def get_candidates() -> (
    list[tuple[str, Position]]
):
    return [
        ("Ada", Position.BACKEND),
        ("Alan", Position.FRONTEND),
        ("Charles", Position.INFRA),
    ]

# Unpack 👇
for name, position in get_candidates():
    print(f"{name}: {position}")
```

  </template>
  <template #right>

```csharp
enum Position {
  Frontend, Backend, Database, Infra
}

// 👇 Tuple as return type
(string, Position)[] GetCandidates() => [
  ("Ada", Position.Backend), // 👈 Tuple
  ("Alan", Position.Frontend),
  ("Charles", Position.Infra),
];

var candidates = GetCandidates();

// Destructure 👇
foreach (var (name, position) in candidates) {
  Console.WriteLine($"{name}: {position}");
}
```

  </template>
</CodeSplitter>

Python calls this **unpacking** and C# calls it **deconstruction**.  The idea is the same.  For `*rest` style unpacking and `_` discards, see [Destructuring and Spread](../basics/destructuring-spread.md).

## Named Tuples

C# lets you name the tuple items inline.  In Python, you declare a `NamedTuple` class once and then create instances of it.

<CodeSplitter>
  <template #left>

```python
from typing import NamedTuple

class Candidate(NamedTuple):
    name: str
    position: Position

ada = Candidate("Ada", Position.BACKEND)
alan = Candidate("Alan", Position.FRONTEND)
charles = Candidate("Charles", Position.INFRA)

print(ada.name)  # "Ada"
print(ada[0])  # "Ada" (still a tuple)

candidate_name, position = alan
print(candidate_name)  # "Alan"
```

  </template>
  <template #right>

```csharp
var ada = (Name: "Ada",
  Position: Position.Backend);
var alan = (Name: "Alan",
  Position: Position.Frontend);
var charles = (Name: "Charles",
  Position: Position.Infra);

Console.WriteLine(ada.Name); // "Ada"

var (candidateName, position) = alan;
Console.WriteLine(candidateName); // "Alan"
```

  </template>
</CodeSplitter>

You can still unpack the tuple and rename the items.  Notice what is different:

- **Python declares the shape first** (a nominal `class`), so a `Candidate` is a type you can import, annotate, and reuse.  C# tuple names are inline and structural.
- **A `NamedTuple` is immutable.**  Assigning `ada.name = "x"` raises `AttributeError`.  A C# `ValueTuple` is a struct with *mutable* fields, so `ada.Name = "x"` compiles.
- To get a changed copy in Python, use `ada._replace(name="Ada Lovelace")`.  It is the same idea as a `with` expression on a C# `record`.

::: warning Skip `collections.namedtuple`
You will see `namedtuple("Candidate", ["name", "position"])` in older code.  It has no types, so `ty` cannot check it.  Use `typing.NamedTuple` instead.
:::

LINQ's .NET 11 [`FullJoin`](./linq.md#full-joins) hands back tuples that you can deconstruct this way, and Python's `zip()`, `enumerate()`, and `dict.items()` all produce tuples you can unpack the same way.

## Aliased Tuple Types

[C# 12 introduced the option to alias any type](https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-12#alias-any-type), which includes tuple types.  Python has the `type` statement ([PEP 695](https://docs.python.org/3/reference/simple_stmts.html#type), Python 3.12+) for the same job.

<CodeSplitter>
  <template #left>

```python
type Candidate = tuple[int, Position]
# 👆 Alias our tuple

candidates: dict[str, Candidate] = {
    "Ada": (3, Position.BACKEND),
    "Alan": (4, Position.FRONTEND),
    "Charles": (5, Position.INFRA),
}

def print_candidates(
    current: dict[str, Candidate],
) -> None:
    # Nested unpacking 👇
    for key, (yoe, pos) in current.items():
        print(f"{key}: {yoe} years, {pos}")

print_candidates(candidates)

# Ada: 3 years, backend
# Alan: 4 years, frontend
# Charles: 5 years, infra
```

  </template>
  <template #right>

```csharp
using Candidate = (
  int YoE,
  Position Position
); // 👆 Alias our tuple

Dictionary<string, Candidate> candidates = new() {
  ["Ada"] = (3, Position.Backend),
  ["Alan"] = (4, Position.Frontend),
  ["Charles"] = (5, Position.Infra),
};

void PrintCandidates(
  Dictionary<string, Candidate> current
) {
  foreach (var (key, v) in current) {
    Console.WriteLine(
      $"{key}: {v.YoE} years, {v.Position}"
    );
  }
}

PrintCandidates(candidates);

// Ada: 3 years, Backend
// Alan: 4 years, Frontend
// Charles: 5 years, Infra
```

  </template>
</CodeSplitter>

::: info Aliases are not the same in both languages
A C# aliased tuple is only valid inside one file, and an aliased tuple cannot refer to another alias.  A Python `type` alias is a normal name: import it from another module and build aliases out of other aliases.

What a Python alias does *not* give you is names for the positions.  `tuple[int, Position]` is still `value[0]` and `value[1]`.  The C# alias carries `YoE` and `Position`.  For names in Python, use a `NamedTuple`.
:::

## Tuples, Tuples, and More Tuples!

In C#, tuples can mimic how object maps work in TypeScript, because the compiler tracks the item names.  In Python, deeply nested *plain* tuples get hard to read quickly.  Here is the same nested "profile with socials" example using `NamedTuple`, which is the closest match to the C# aliased tuple:

<CodeSplitter>
  <template #left>

```python
class Platform(StrEnum):
    MASTODON = "Mastodon"
    BLUESKY = "Bluesky"
    THREADS = "Threads"

class Social(NamedTuple):
    handle: str
    platform: Platform

class Profile(NamedTuple):
    name: str
    socials: list[Social]  # 👈 Nested

def get_profiles() -> list[Profile]:
    charles = [
        Social("@chrlschn", Platform.MASTODON),
        Social("@chrlschn", Platform.BLUESKY),
    ]
    sandra = [
        Social("@sndrchn", Platform.THREADS),
    ]
    return [
        Profile("Charles", charles),
        Profile("Sandra", sandra),
    ]

profiles = get_profiles()
print(profiles[0].name)  # "Charles"
print(profiles[0].socials[0].handle)
# "@chrlschn"
print(profiles[1].name)  # "Sandra"
print(profiles[1].socials[0].handle)
# "@sndrchn"
```

  </template>
  <template #right>

```csharp
// An aliased tuple with another tuple
// array as a property `Socials`
using Profile = (
  string Name,
  (
    string Handle,
    Platform Platform
  )[] Socials // 👈 Array of tuples
);

enum Platform { Mastodon, Bluesky, Threads }

Profile[] GetProfiles() => [
  ("Charles", [
    ("@chrlschn", Platform.Mastodon),
    ("@chrlschn", Platform.Bluesky),
  ]),
  ("Sandra", [
    ("@sndrchn", Platform.Threads)
  ]),
];

var profiles = GetProfiles();
Console.WriteLine(profiles[0].Name);
// "Charles"
Console.WriteLine(profiles[0].Socials[0].Handle);
// "@chrlschn"
Console.WriteLine(profiles[1].Name);
// "Sandra"
Console.WriteLine(profiles[1].Socials[0].Handle);
// "@sndrchn"
```

  </template>
</CodeSplitter>

The plain-tuple version works too (`type Profile = tuple[str, list[tuple[str, Platform]]]`) and Python aliases can nest without the C# restriction.  But then you read `profiles[0][1][0][0]` and nobody knows what that is.  Compare:

```python
# Plain tuples: what is [1][0][0]?
print(plain[0][1][0][0])  # "@chrlschn"

# NamedTuple: self-documenting
print(profiles[0].socials[0].handle)  # "@chrlschn"
```

The runnable files for this page are in [`src/python/scripts/intermediate/tuples/`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/python/scripts/intermediate/tuples) and [`src/csharp/fileapps/intermediate/tuples/`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/csharp/fileapps/intermediate/tuples).

::: info Limitations on the C# side
The C# `using` alias has to appear at the top of the file, and it cannot refer to another aliased tuple.  Neither limit applies to a Python `type` statement.
:::

## Tuples as dictionary keys

One more thing a Python tuple does that you will use constantly: because it is immutable and hashable, it is a natural composite key.

```python
distance_km: dict[tuple[str, str], float] = {
    ("London", "Paris"): 344.0,
    ("Paris", "Berlin"): 878.0,
}

print(distance_km[("London", "Paris")])  # 344.0
```

In C#, the same job is done with a tuple key as well (`Dictionary<(string, string), double>`), because `ValueTuple` implements structural equality.  A `record` works too.  A `list` cannot be a key in Python (it is mutable), and a Python `NamedTuple` or `frozen=True` dataclass can.
