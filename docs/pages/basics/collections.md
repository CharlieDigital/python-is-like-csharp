# Collections

In Python, the workhorse collections are built in: `list`, `tuple`, `dict`, and `set`.  A `list` is dynamic and resizable, and a `dict` preserves insertion order (guaranteed since 3.7).  The `collections` module adds `deque`, `Counter`, `defaultdict`, and friends.  Comprehensions give you a literal-like syntax for building them (see [Iteration](./iteration.md#comprehensions)).

C# provides multiple collection types with strong typing and optimized performance.  The `List<T>` class is the closest equivalent to Python's `list`, offering dynamic resizing and methods like `Add` and `Remove`.  For key-value storage, C# uses `Dictionary<TKey, TValue>` (or `OrderedDictionary<TKey, TValue>` when order matters) and `HashSet<T>` provides a unique-value collection like Python's `set`.  Unlike Python, C# also has fixed-size arrays (`int[] numbers = new int[5];`), which must have a predefined length, making them more memory-efficient.

A key distinction is that Python's `list[Dog]` is a *hint*.  `dogs: list[Dog] = []` will happily accept `{"breed": "Siamese", "purrs": True}` or even `42` at runtime without complaint, and `ty` is the only thing that objects.  C# refuses to compile that for a `List<Dog>`, and the list cannot hold a non-`Dog` at runtime.  Use a Pydantic `list[Dog]` field when the data comes from outside to get that enforcement back.

## Arrays and Lists

Python has no fixed-size array in everyday use.  A `list` covers both roles, and a `tuple` is the immutable version.  Compare to a C# array.

<CodeSplitter>
  <template #left>

```python
# Explicit type
pets: list[str] = ["Tomi", "Rascal", "Puck"]

# Implicit type
pets2 = ["Tomi", "Rascal", "Puck"]

# Copy
pets3 = [*pets2]  # Or pets2.copy()

# Access
tomi = pets3[0]  # "Tomi"

# Slice
pets3[0:2]  # ["Tomi", "Rascal"]
```

  </template>
  <template #right>

```csharp
// Explicit type
string[] pets = ["Tomi", "Rascal", "Puck"];

// Implicit type
var pets2 = new[] {"Tomi", "Rascal", "Puck"};

// Copy (Need explicit type here)
string[] pets3 = [.. pets2];

// Access
var tomi = pets3[0]; // "Tomi"

// Slice
var firstTwo = pets3[0..2]; // ["Tomi", "Rascal"]
```

  </template>
</CodeSplitter>

::: warning
Unlike Python lists, C# arrays are **fixed size** at initialization.  To increase the size of the array, a new allocation will be necessary.  C# `List<T>` represents a dynamically sized array-like structure and is what you want most of the time.
:::

## Lists

<CodeSplitter>
  <template #left>

```python
# Initializer
friends: list[str] = ["Christi"]

# Add to end
friends.append("Ram")
friends.append("Minli")

# Access
ram = friends[1]  # "Ram"
```

  </template>
  <template #right>

```csharp
// Initializer
List<string> friends = ["Christi"];

// Add to end
friends.Add("Ram");
friends.Add("Minli");

// Access
var ram = friends[1]; // "Ram"
```

  </template>
</CodeSplitter>

In C#, a `List<T>` is a collection that can grow as new elements are added.

C# 15 [collection expression arguments](https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-15#collection-expression-arguments) let us pass constructor arguments before the elements:

```csharp
List<int> numbers = [with(capacity: 8), 10, 20];
```

::: tip Idiomatic Python: annotate parameters with the abstract type
Accept `Sequence[str]` or `Iterable[str]` from `collections.abc` in function parameters, and return a concrete `list[str]`.  This is Python's version of taking `IEnumerable<T>` or `IReadOnlyList<T>` in C#.  Callers can then pass a list, a tuple, or a generator.
:::

## Stacks

A Python `list` doubles as a stack.  There is no separate `Stack` type.

<CodeSplitter>
  <template #left>

```python
tasks: list[str] = []
tasks.append("task1")
tasks.append("task2")
task2 = tasks.pop()  # "task2"

# Peek
task1 = tasks[-1]  # "task1"
```

  </template>
  <template #right>

```csharp
var tasks = new Stack<string>();
tasks.Push("task1");
tasks.Push("task2");
var task2 = tasks.Pop(); // "task2"

// Peek
var task1 = tasks.Peek(); // "task1"
```

  </template>
</CodeSplitter>

## Queues

<CodeSplitter>
  <template #left>

```python
from collections import deque

tasks: deque[str] = deque()
tasks.append("task1")
tasks.append("task2")
task1 = tasks.popleft()  # "task1"

# Peek
task2 = tasks[0]  # "task2"
```

  </template>
  <template #right>

```csharp
var tasks = new Queue<string>();
tasks.Enqueue("task1");
tasks.Enqueue("task2");
var task1 = tasks.Dequeue(); // "task1"

// Peek
var task2 = tasks.Peek(); // "task2"
```

  </template>
</CodeSplitter>

::: tip Idiomatic Python: `deque` for queues, never `list.pop(0)`
`list.pop(0)` works but shifts every remaining element, so it is O(n).  `collections.deque` gives O(1) at both ends.  For work shared between threads or tasks, use `queue.Queue` or `asyncio.Queue` (the cousins of C#'s `BlockingCollection<T>` and `Channel<T>`).
:::

## Dictionaries

Python's `dict` always preserves insertion order, so it behaves like C#'s `OrderedDictionary<TKey, TValue>` (new in .NET 9).  The plain C# `Dictionary<TKey, TValue>` makes no ordering promise.

<CodeSplitter>
  <template #left>

```python
name_to_age = {
    "Anne": 12,
    "Bert": 23,
    "Carl": 43,
}

name_to_age["Didi"] = 55

# Enumerate
for age in name_to_age.values():
    print(age)  # 12, 23, 43, 55
```

  </template>
  <template #right>

```csharp
OrderedDictionary<string, int> nameToAge = new() {
  ["Anne"] = 12,
  ["Bert"] = 23,
  ["Carl"] = 43,
};

nameToAge.Add("Didi", 55);

// Enumerate
foreach (var age in nameToAge.Values) {
  Console.WriteLine(age); // 12, 23, 43, 55
}
```

  </template>
</CodeSplitter>

Here, the [`OrderedDictionary`](https://learn.microsoft.com/en-us/dotnet/api/system.collections.generic.ordereddictionary-2?view=net-11.0) type preserves the order of insertion like a Python `dict`.

Alternatively, if the order of insertion doesn't matter in C#:

<CodeSplitter>
  <template #left>

```python
name_to_age: dict[str, int] = {
    "Anne": 12,
    "Bert": 23,
    "Carl": 43,
}

name_to_age["Didi"] = 55

for name, age in name_to_age.items():
    print(name, age)
```

  </template>
  <template #right>

```csharp
var nameToAge = new Dictionary<string, int> {
  ["Anne"] = 12,
  ["Bert"] = 23,
  ["Carl"] = 43,
};

nameToAge.Add("Didi", 55);

foreach (var (name, age) in nameToAge) {
  Console.WriteLine($"{name} {age}"); // Unordered
}
```

  </template>
</CodeSplitter>

Missing keys are where the two APIs differ the most:

<CodeSplitter>
  <template #left>

```python
name_to_age["Zed"]
# KeyError: 'Zed'

name_to_age.get("Zed")  # None
name_to_age.get("Zed", 0)  # 0

if "Zed" in name_to_age:
    ...
```

  </template>
  <template #right>

```csharp
var zed = nameToAge["Zed"];
// KeyNotFoundException

if (nameToAge.TryGetValue("Zed", out var age)) {
  // Use age
}

nameToAge.GetValueOrDefault("Zed"); // 0

nameToAge.ContainsKey("Zed"); // false
```

  </template>
</CodeSplitter>

::: tip Idiomatic Python: `defaultdict` and `Counter`
Grouping and counting are so common that the standard library has dedicated dictionaries.  `defaultdict(list)` creates the list on first access, and `Counter("mississippi").most_common(2)` counts for you.  In C# you would reach for [`GroupBy` and `CountBy` in LINQ](../intermediate/linq.md).
:::

## Sets

<CodeSplitter>
  <template #left>

```python
unique_ids: set[int] = set()
unique_ids.add(5)
unique_ids.add(1)
unique_ids.add(5)

for unique_id in sorted(unique_ids):
    print(unique_id)  # 1, 5
```

  </template>
  <template #right>

```csharp
var uniqueIds = new HashSet<int>();
uniqueIds.Add(5);
uniqueIds.Add(1);
uniqueIds.Add(5);

foreach (var id in uniqueIds) {
  Console.WriteLine(id); // 5, 1
}
```

  </template>
</CodeSplitter>

::: warning A Python `set` is not insertion ordered
A `set` iterates in hash order, so do not count on the order.  If you want to de-duplicate *and* keep the order, use `list(dict.fromkeys([5, 1, 5]))`, which gives `[5, 1]`.
:::

We can also use a case-insensitive comparison for uniqueness:

<CodeSplitter>
  <template #left>

```python
inputs = ["Ada", "ada"]
names = {n.casefold() for n in inputs}
print(len(names))  # 1
```

  </template>
  <template #right>

```csharp
string[] inputs = ["Ada", "ada"];
HashSet<string> names = [
  with(StringComparer.OrdinalIgnoreCase),
  .. inputs
];
Console.WriteLine(names.Count); // 1
```

  </template>
</CodeSplitter>

## Advanced

This section introduced some of the congruent collection types, but there are several other interesting collection types in both standard libraries that have useful semantics such as:

- **Read-only views**: Python's `collections.abc.Sequence` and `Mapping` types (and `types.MappingProxyType`) versus C#'s [`ReadOnlyCollection<T>`](https://learn.microsoft.com/en-us/dotnet/api/system.collections.objectmodel.readonlycollection-1?view=net-11.0).
- **Immutability**: `tuple` and `frozenset` versus C#'s [immutable collections](https://learn.microsoft.com/en-us/dotnet/api/system.collections.immutable.immutablelist-1?view=net-11.0) (which create a new copy of the list when it is modified).
- **Concurrent read/write**: In CPython, single operations on the built-in collections are atomic under the GIL, but `queue.Queue` is the documented thread-safe choice; C# has [thread-safe collections](https://learn.microsoft.com/en-us/dotnet/standard/collections/thread-safe/) for multi-threaded access.
- **Memory-mapped or inlined collections for speed**: `array.array` and `memoryview` in Python versus C#'s [`Span<T>`](https://learn.microsoft.com/en-us/archive/msdn-magazine/2018/january/csharp-all-about-span-exploring-a-new-net-mainstay) (managed access to contiguous regions of memory).

If you need numeric arrays at scale in Python, you will reach for NumPy.  In .NET, `Span<T>` and the types in `System.Numerics` are the places to start.
