# LINQ

LINQ (Language Integrated Query) is one of the "killer apps" of C#.  It works on in-memory collections *and* it translates to SQL when you query a database through Entity Framework Core.  Python has no single feature with that name, but it has everything you need to do the same work: **comprehensions**, **generator expressions**, a handful of **builtins** (`sum`, `min`, `max`, `any`, `all`, `sorted`), and two standard library modules, [`itertools`](https://docs.python.org/3/library/itertools.html) and [`functools`](https://docs.python.org/3/library/functools.html).

The big difference is style.  LINQ is a *method chain* (`Where().Select().OrderBy()`).  Python reads *inside out*: you write what you want in a comprehension and let the loop machinery run it.  Both are lazy where it matters.  A C# query on `IEnumerable<T>` is [deferred](https://learn.microsoft.com/en-us/dotnet/csharp/linq/get-started/introduction-to-linq-queries#classification-table), and a Python **generator expression** is also deferred.  A **list comprehension** is eager, which is the same as ending a LINQ query with `.ToList()`.

::: tip Idiomatic Python: don't chain `map()` and `filter()`
Python has `map()` and `filter()` builtins, so the literal translation of `Where().Select()` is possible.  It is also not how Python developers write it.  Use a comprehension:

```python
# Literal translation of Where().Select(). Legal, but not idiomatic.
names = list(
    map(
        lambda c: c.name,
        filter(lambda c: c.position == Position.BACKEND, candidates),
    )
)

# Idiomatic: one comprehension, read left to right
names = [c.name for c in candidates if c.position == Position.BACKEND]
```

The comprehension is shorter, faster (no lambda call per item), and `ty` infers the element type without help.
:::

::: tip To really see the full utility of LINQ and expression trees...
Be sure to check out [Databases and ORMs](./databases-and-orms.md).  C# LINQ can read your lambda as an *expression tree* and turn it into SQL.  Python cannot, so SQLAlchemy overloads operators (`Runner.name == "Ada"` builds a SQL expression instead of returning a `bool`).
:::

## Setup

Our examples below assume the following starting model:

<CodeSplitter>
  <template #left>

```python
from dataclasses import dataclass
from enum import StrEnum

class Position(StrEnum):
    FRONTEND = "frontend"
    BACKEND = "backend"
    DATABASE = "database"
    INFRA = "infra"

@dataclass(frozen=True)
class Candidate:
    name: str
    position: Position
    yoe: int
    tech: list[str]

candidates = [
    Candidate("Ada", Position.BACKEND, 5,
        ["C#", "Node.js", "Go"]),
    Candidate("Alan", Position.FRONTEND, 3,
        ["React", "Vue", "C#", "MongoDB"]),
    Candidate("Charles", Position.DATABASE, 7,
        ["Postgres", "MongoDB"]),
]
```

  </template>
  <template #right>

```csharp
enum Position {
  Frontend, Backend, Database, Infra
}

record Candidate(
  string Name,
  Position Position,
  int YoE,
  string[] Tech
);

var candidates = new List<Candidate> {
  new("Ada", Position.Backend, 5,
    ["C#", "Node.js", "Go"]),
  new("Alan", Position.Frontend, 3,
    ["React", "Vue", "C#", "MongoDB"]),
  new("Charles", Position.Database, 7,
    ["Postgres", "MongoDB"])
};
```

  </template>
</CodeSplitter>

The runnable version of everything on this page is in [`src/python/scripts/intermediate/linq/`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/python/scripts/intermediate/linq) and [`src/csharp/fileapps/intermediate/linq/`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/csharp/fileapps/intermediate/linq).

## Filtering and Projecting

<CodeSplitter>
  <template #left>

```python
# Filter
backend = [
    c for c in candidates
    if c.position == Position.BACKEND
]  # [Ada]

# Project
names = [c.name for c in candidates]
# ["Ada", "Alan", "Charles"]

# Combine
backend_names = [
    c.name for c in candidates
    if c.position == Position.BACKEND
]  # ["Ada"]
```

  </template>
  <template #right>

```csharp
// Filter
var backend = candidates.Where(
  c => c.Position == Position.Backend
); // { Ada }

// Project
var names = candidates.Select(
  c => c.Name
); // ["Ada", "Alan", "Charles"]

// Combine
var backendNames = candidates.Where(
  c => c.Position == Position.Backend
).Select(
  c => c.Name
); // ["Ada"]
```

  </template>
</CodeSplitter>

Notice that the Python results are real `list` objects (the comprehension ran).  The C# results are queries that have not run yet.  We'll come back to that in [Lazy vs Eager](#lazy-vs-eager).

Finding a single match:

<CodeSplitter>
  <template #left>

```python
# Find single (or None)
ada = next(
    (c for c in candidates if c.name == "Ada"),
    None,
)
# Candidate(name="Ada", ...)
```

  </template>
  <template #right>

```csharp
// Find single
var ada = candidates.FirstOrDefault(
  c => c.Name == "Ada"
);
// Candidate { Name = "Ada", ... }
```

  </template>
</CodeSplitter>

`next()` pulls the first item from the generator expression and stops.  Without the `None` default it raises `StopIteration` when nothing matches, which is the Python version of `First()` throwing `InvalidOperationException`.

Here, we find the min and max:

<CodeSplitter>
  <template #left>

```python
min_exp = min(
    candidates, key=lambda c: c.yoe
)
print(min_exp.name)  # "Alan"

max_exp = max(
    candidates, key=lambda c: c.yoe
)
print(max_exp.name)  # "Charles"
```

  </template>
  <template #right>

```csharp
var minExp = candidates.MinBy(c => c.YoE);
Console.WriteLine(minExp.Name); // "Alan"

var maxExp = candidates.MaxBy(c => c.YoE);
Console.WriteLine(maxExp.Name); // "Charles"
```

  </template>
</CodeSplitter>

The `key=` argument is Python's `MinBy` selector.  For a plain attribute, `operator.attrgetter("yoe")` is a lambda-free alternative that some teams prefer.

## Reducing and Aggregating

C#'s `Aggregate()` has a Python twin in `functools.reduce()`, and you can use it.  Most Python code just writes the loop, because a loop with a `defaultdict` is easier to read than a lambda that mutates an accumulator.

<CodeSplitter>
  <template #left>

```python
from collections import defaultdict

# Accumulate a map of tech to candidates
tech_to_candidates: dict[str, list[str]] = (
    defaultdict(list)
)

for c in candidates:
    for t in c.tech:
        tech_to_candidates[t].append(c.name)
```

  </template>
  <template #right>

```csharp
// Accumulate a map of tech to candidates
var techToCandidates = candidates.Aggregate(
  new Dictionary<string, List<string>>(),
  (map, c) => {
    foreach (var t in c.Tech) {
      if (!map.ContainsKey(t)) {
        map[t] = new();
      }

      map[t].Add(c.Name);
    }

    return map;
  }
);
```

  </template>
</CodeSplitter>

Both return a similar structure:

```json
{
  "C#": ["Ada", "Alan"],
  "Node.js": ["Ada"],
  "Go": ["Ada"],
  "React": ["Alan"],
  "Vue": ["Alan"],
  "MongoDB": ["Alan", "Charles"],
  "Postgres": ["Charles"]
}
```

::: tip Idiomatic Python: reach for the specialized builtin first
`reduce()` is the most general tool and the least readable.  Before you write one, check for a builtin that already has the job: `sum()`, `min()`, `max()`, `any()`, `all()`, `len()`, `sorted()`, and `collections.Counter` (which is `CountBy()` from C#).  `defaultdict` and dict comprehensions cover most of what `Aggregate()` and `ToDictionary()` do.
:::

Another example, a sum of all years of experience:

<CodeSplitter>
  <template #left>

```python
total_yoe = sum(c.yoe for c in candidates)
print(total_yoe)  # 15

total_yoe_a = sum(
    c.yoe for c in candidates
    if c.name.startswith("A")
)
print(total_yoe_a)  # 8
```

  </template>
  <template #right>

```csharp
var totalYoe = candidates.Sum(c => c.YoE);
Console.WriteLine(totalYoe); // 15

var totalYoe2 = candidates
  .Where(c => c.Name.StartsWith("A"))
  .Sum(c => c.YoE);
Console.WriteLine(totalYoe2);  // 8
```

  </template>
</CodeSplitter>

The argument to `sum()` is a generator expression, so no intermediate list is built.  That matches what `Where().Sum()` does in LINQ.

## Lazy vs Eager

This is the part of LINQ that trips people up in both directions.  Here is the same experiment on both sides: build a pipeline with a side effect so we can see *when* it runs.

<CodeSplitter>
  <template #left>

```python
def noisy(n: int) -> int:
    print(f"visit {n}")
    return n

lazy = (noisy(n) for n in range(3))
print("built")  # nothing visited yet

first = next(lazy)  # "visit 0"
rest = list(lazy)   # "visit 1", "visit 2"
again = list(lazy)  # [] 👈 exhausted
```

  </template>
  <template #right>

```csharp
int Noisy(int n) {
  Console.WriteLine($"visit {n}");
  return n;
}

var lazy = Enumerable.Range(0, 3)
  .Select(Noisy);
Console.WriteLine("built"); // nothing yet

var first = lazy.First(); // "visit 0"
var rest = lazy.ToList(); // visits 0, 1, 2
var again = lazy.ToList(); // 👈 visits again
```

  </template>
</CodeSplitter>

Both are deferred.  The difference is what happens on the second pass.  A LINQ query is a *recipe* and re-runs every time you enumerate it.  A Python generator is a *cursor* and is consumed after one pass.

::: warning A generator is a one-shot iterator
If you need to loop over the results twice in Python, build a `list` (a list comprehension, or `list(gen)`).  If you pass a generator to a function that loops twice, the second loop silently sees nothing.  C# gives you the right answer on the second pass (plus an analyzer warning about multiple enumeration).  Python gives you an empty result and no warning.

A function that accepts `Iterable[T]` may be handed either a list or a generator.  If it needs two passes, call `list()` on the argument first.  See [Iterators and Enumerables](./iterators-enumerables.md).
:::

## The itertools Toolbox

For everything that is not a filter, a projection, or a simple aggregate, look in [`itertools`](https://docs.python.org/3/library/itertools.html) first.  Here is a quick map from LINQ operators to Python:

| LINQ                       | Python                                                 |
| -------------------------- | ------------------------------------------------------ |
| `Where`                    | `[x for x in xs if ...]`                               |
| `Select`                   | `[f(x) for x in xs]`                                   |
| `SelectMany`               | `[y for x in xs for y in x.items]` or `chain.from_iterable` |
| `First` / `FirstOrDefault` | `next(iter(xs))` / `next(iter(xs), None)`              |
| `Any` / `All`              | `any(...)` / `all(...)`                                |
| `Count`                    | `len(xs)` or `sum(1 for x in xs if ...)`               |
| `Sum` / `Min` / `Max`      | `sum()` / `min()` / `max()`                            |
| `MinBy` / `MaxBy`          | `min(xs, key=...)` / `max(xs, key=...)`                |
| `OrderBy` / `ThenBy`       | `sorted(xs, key=...)` (tuple keys for `ThenBy`)        |
| `OrderByDescending`        | `sorted(xs, key=..., reverse=True)`                    |
| `GroupBy`                  | `itertools.groupby` (sort first!) or `defaultdict`     |
| `Distinct`                 | `set(xs)` or `dict.fromkeys(xs)` (keeps order)         |
| `Skip` / `Take`            | `itertools.islice(xs, n, None)` / `islice(xs, n)`      |
| `TakeWhile` / `SkipWhile`  | `itertools.takewhile` / `itertools.dropwhile`          |
| `Chunk`                    | `itertools.batched(xs, n)`                             |
| `Concat`                   | `itertools.chain(a, b)`                                |
| `Zip`                      | `zip(a, b)` (use `strict=True` to catch length bugs)   |
| `ToDictionary`             | `{k(x): v(x) for x in xs}`                             |
| `ToHashSet`                | `{x for x in xs}`                                      |
| `Aggregate`                | `functools.reduce` (or a loop)                         |
| `Reverse`                  | `reversed(xs)` or `xs[::-1]`                           |

::: warning `groupby` needs sorted input
`itertools.groupby` groups *consecutive* equal keys, like a Unix `uniq`.  LINQ's `GroupBy` groups the whole sequence.  Sort by the same key first, or collect into a `defaultdict(list)` as we did above.

```python
by_position = sorted(candidates, key=attrgetter("position"))
for position, group in groupby(by_position, key=attrgetter("position")):
    print(position, [c.name for c in group])
```
:::

There is no `Take`/`Skip` slicing on generators (`gen[1:3]` fails because a generator has no length or index), which is why `islice` exists.  On a `list`, normal slicing `xs[1:3]` works and is more direct.

## Full Joins

.NET 11 adds [`FullJoin`](https://learn.microsoft.com/en-us/dotnet/core/whats-new/dotnet-11/libraries#linq-join-improvements) to LINQ.  It returns the matches *plus* the rows that only exist on one side.

Say we have one list of candidates and one list of people who were assigned an interview:

<CodeSplitter>
  <template #left>

```python
candidates = ["Ada", "Alan"]
assignees = ["Alan", "Didi"]

# No built-in: collect the keys, look up both
names = dict.fromkeys(
    [*candidates, *assignees]
)  # dict keeps insertion order

rows = [
    (n if n in candidates else None,
     n if n in assignees else None)
    for n in names
]
# [("Ada", None), ("Alan", "Alan"),
#  (None, "Didi")]
```

  </template>
  <template #right>

```csharp
string[] candidates = ["Ada", "Alan"];
string[] assignees = ["Alan", "Didi"];

var rows = candidates.FullJoin(
  assignees,
  c => c,
  a => a
);

foreach (var (c, a) in rows) {
  Console.WriteLine($"{c} | {a}");
}
// "Ada | "        👈 Left only
// "Alan | Alan"   👈 Matched
// " | Didi"       👈 Right only
```

  </template>
</CodeSplitter>

The missing side comes back as `default` (so `null` for `string`).  Without a result selector, you get a tuple of both sides.  Pass one as the last argument to shape the row yourself.

::: info In-memory and beyond
`FullJoin` is available on `Enumerable`, `Queryable`, and `AsyncEnumerable`.  Whether your provider can translate it to SQL is a different question, so check before relying on it in an EF Core query.
:::

For large lists, build a `dict` keyed by the join key instead of using `in` on a list (each `in` is a linear scan).  If you are doing real relational work in Python (joins, group-bys, pivots) on big data, look at `polars` or `pandas`.  They are the closest thing to LINQ-over-tables.

## Read More

C#'s `System.Linq` library has more operators than what we covered here.  [Check out the docs for more examples](https://learn.microsoft.com/en-us/dotnet/api/system.linq.enumerable.aggregate?view=net-11.0) including `.Min()`/`.Max()`, `.Skip()`, `.Take()`, `.TakeWhile()`, and more.

On the Python side, the [itertools recipes](https://docs.python.org/3/library/itertools.html#itertools-recipes) section is the best reference for building your own operators.  We'll also look at how LINQ gets used in .NET's first party ORM, [Entity Framework Core](./databases-and-orms.md), and how Python covers the same ground with SQLAlchemy.
