# Iterators and Enumerables

Python [iterators](https://docs.python.org/3/glossary.html#term-iterator) map to C# [`IEnumerator<T>`](https://learn.microsoft.com/en-us/dotnet/api/system.collections.generic.ienumerator-1?view=net-11.0), and Python [iterables](https://docs.python.org/3/glossary.html#term-iterable) map to C# [`IEnumerable<T>`](https://learn.microsoft.com/en-us/dotnet/api/system.collections.generic.ienumerable-1?view=net-11.0).  Both pairs give you forward-only, read-only access to a sequence of values, one at a time.

If you have read the [LINQ](./linq.md) page, you have already used these.  Every comprehension, generator expression, and `for` loop in Python runs on the iterator protocol, just like `foreach` and every LINQ operator run on `IEnumerable<T>`.

| Concept                        | Python                               | C#                                    |
| ------------------------------ | ------------------------------------ | ------------------------------------- |
| Something you can loop over    | **`Iterable[T]`** (has `__iter__`)   | **`IEnumerable<T>`** (`GetEnumerator`) |
| The cursor that does the loop  | **`Iterator[T]`** (has `__next__`)   | **`IEnumerator<T>`** (`MoveNext`, `Current`) |
| End of sequence                | `raise StopIteration`                | `MoveNext()` returns `false`          |
| The loop                       | `for x in xs:`                       | `foreach (var x in xs)`               |
| Lazy producer, written as code | generator function with `yield`      | method with `yield return`            |
| Lazy producer, one line        | generator expression `(f(x) for ...)` | a LINQ query                         |

## Working with Iterators and Enumerables

<CodeSplitter>
  <template #left>

```python
name_to_age = {
    "Anne": 12,
    "Bert": 23,
    "Carl": 43,
}

# Enumerate
for age in name_to_age.values():
    print(age)  # 12, 23, 43

# Convert to a list
ages = list(name_to_age.values())
```

  </template>
  <template #right>

```csharp
OrderedDictionary<string, int> nameToAge = new() {
  ["Anne"] = 12,
  ["Bert"] = 23,
  ["Carl"] = 43,
};

// Enumerate
foreach (var entry in nameToAge.Values) {
  Console.WriteLine(entry); // 12, 23, 43
}

// Convert to List<T> (T is inferred)
var ages = nameToAge.Values.ToList();
```

  </template>
</CodeSplitter>

A Python `dict` keeps insertion order (guaranteed since 3.7), so it matches C#'s `OrderedDictionary<TKey, TValue>` rather than the unordered `Dictionary`.  `name_to_age.values()` is a *view*, not a copy.  It is iterable and it reflects later changes to the dict.

## What `for` Does Under the Hood

A `for` loop calls `iter()` to get an iterator, then calls `next()` until the iterator raises `StopIteration`.  A `foreach` calls `GetEnumerator()`, then `MoveNext()` until it returns `false`.

<CodeSplitter>
  <template #left>

```python
numbers = [10, 20, 30]

it = iter(numbers)  # 👈 Get the cursor
while True:
    try:
        n = next(it)  # 👈 Move + read
    except StopIteration:
        break  # 👈 End of sequence
    print(n)

# Same as:
for n in numbers:
    print(n)
```

  </template>
  <template #right>

```csharp
int[] numbers = [10, 20, 30];

using var e =
  ((IEnumerable<int>)numbers)
    .GetEnumerator(); // 👈 Get the cursor
while (e.MoveNext()) { // 👈 Move
  var n = e.Current; // 👈 Read
  Console.WriteLine(n);
}

// Same as:
foreach (var n in numbers) {
  Console.WriteLine(n);
}
```

  </template>
</CodeSplitter>

You almost never write this by hand.  It is useful to know because it explains the behaviors that surprise people:

- `next(it, None)` returns a default instead of raising at the end, like `FirstOrDefault()`.
- An *iterator* is itself iterable (`iter(it) is it`), so you can pass a half-consumed generator to a `for` loop and it picks up where it left off.
- An *iterator* is **single-use**.  A `list`, `dict`, or your own iterable class produces a *fresh* iterator on each `iter()` call, so you can loop over it as many times as you want.  C# `IEnumerator<T>` is single-use in the same way, but you rarely hold one, because `foreach` and LINQ call `GetEnumerator()` for you every time.

## Writing Your Own Iterable

To make a class loop-able, implement `__iter__`.  In C#, you implement `IEnumerable<T>`.  In both languages the easy way is to write the method as a generator (`yield` / `yield return`) and let the compiler build the iterator for you.

<CodeSplitter>
  <template #left>

```python
from collections.abc import Iterator

class Countdown:
    def __init__(self, start: int) -> None:
        self.start = start

    # 👇 A generator method
    def __iter__(self) -> Iterator[int]:
        n = self.start
        while n > 0:
            yield n
            n -= 1

countdown = Countdown(3)
print(list(countdown))  # [3, 2, 1]
print(list(countdown))  # [3, 2, 1] 👈 again
print(sum(countdown))  # 6
```

  </template>
  <template #right>

```csharp
using System.Collections;

class Countdown(int start) : IEnumerable<int> {
  // 👇 An iterator method
  public IEnumerator<int> GetEnumerator() {
    for (var n = start; n > 0; n--) {
      yield return n;
    }
  }

  IEnumerator IEnumerable.GetEnumerator() =>
    GetEnumerator();
}

var countdown = new Countdown(3);
Console.WriteLine(
  string.Join(", ", countdown) // 3, 2, 1
);
Console.WriteLine(countdown.Sum()); // 6
```

  </template>
</CodeSplitter>

::: tip Idiomatic Python: let `yield` build the iterator
You *can* write the iterator by hand: an iterable class whose `__iter__` returns a second class with `__next__` that raises `StopIteration` at the end.  It works, but it is 20 lines for what a 4 line generator does.  The by-hand version is in [`iterators_demo.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/intermediate/iterators_enumerables/iterators_demo.py) so you can see what the generator is generating.

Generators, `yield`, and `send()` get their own page: [Generators and Yield](../advanced/generators-yield.md).
:::

## Which Parameter Type Should You Accept?

C# developers learn early to accept `IEnumerable<T>` when you only loop, and return a concrete `List<T>` or `IReadOnlyList<T>` when callers need more.  The same rule applies in typed Python.  The names are in `collections.abc`:

| You need to...                         | Python parameter type      | C# parameter type        |
| -------------------------------------- | -------------------------- | ------------------------ |
| Loop once                              | `Iterable[T]`              | `IEnumerable<T>`         |
| Loop, know `len()`, test `in`          | `Collection[T]`            | `IReadOnlyCollection<T>` |
| Index (`xs[0]`), slice, loop many times | `Sequence[T]`             | `IReadOnlyList<T>`       |
| Look up by key                         | `Mapping[K, V]`            | `IReadOnlyDictionary<K, V>` |
| Mutate it                              | `list[T]` / `dict[K, V]`   | `List<T>` / `Dictionary<K, V>` |

```python
from collections.abc import Iterable

# Accept the widest type that works, return a concrete one
def evens(numbers: Iterable[int]) -> list[int]:
    return [n for n in numbers if n % 2 == 0]

evens([1, 2, 3, 4])           # list
evens(range(10))              # range
evens(n * 2 for n in (1, 2))  # generator
```

::: warning `Iterable[T]` hides the single-use problem
If a function takes `Iterable[T]` and loops *twice*, it works for a `list` and silently returns nothing the second time for a generator.  In C# the type system has the same hole with `IEnumerable<T>` (lazy queries re-run, which is slow rather than wrong).  If you need two passes in Python, take a `Sequence[T]`, or call `list()` on the argument at the top of the function.
:::

## Type Safety

Annotate the return type of every generator or iterator method.  `ty` then knows what each loop variable is:

```python
def squares(limit: int) -> Iterator[int]:
    for n in range(limit):
        yield n * n

for s in squares(3):
    print(s.bit_length())  # `ty` knows `s` is an int
```

Python also has `Generator[YieldType, SendType, ReturnType]` for generators that use `send()` or `return`.  For plain loops, `Iterator[T]` or `Iterable[T]` is the right annotation.  The C# counterpart is the return type of an iterator method: `IEnumerable<T>` or `IEnumerator<T>` (and `IAsyncEnumerable<T>` for async streams, which is `AsyncIterator[T]` in Python).

The runnable examples for this page are in [`src/python/scripts/intermediate/iterators_enumerables/`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/python/scripts/intermediate/iterators_enumerables).
