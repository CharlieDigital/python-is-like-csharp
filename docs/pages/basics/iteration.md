# Iteration

Python and C# both loop with `for` and `while`, but the `for` means different things.  Python's `for` is what C# calls `foreach`: it walks any *iterable* (`for entry in entries`).  There is no C-style `for (int i = 0; i < 10; i++)` in Python; you write `for i in range(10)` instead.  Python also has no `do-while`.

In C#, the classic `for` loop is available and `foreach` iterates anything that implements `IEnumerable<T>`.  Conditions must evaluate to `bool`, so C# avoids Python's truthiness pitfalls (see [Conditionals](./conditionals.md#equality-and-truthiness)).

C#'s [**LINQ** (Language Integrated Query)](../intermediate/linq.md) enables functional-style iteration using `.Select()` and `.Where()`.  Python's counterpart is the *comprehension*, which is the idiomatic way to transform and filter collections.

## `for` and `foreach`

<CodeSplitter>
  <template #left>

```python
for i in range(10):
    ...

for entry in entries:
    ...

# Step and reverse
range(0, 10, 3)  # 0, 3, 6, 9
reversed(entries)
```

  </template>
  <template #right>

```csharp
for (var i = 0; i < 10; i++) {

}

foreach (var entry in entries) {

}

// Step and reverse
for (var i = 0; i < 10; i += 3) { }
Enumerable.Reverse(entries); // Lazy
```

  </template>
</CodeSplitter>

::: tip Idiomatic Python: do not loop with `range(len(...))`
If you find yourself writing `for i in range(len(pets)): pets[i]`, you are writing C# in Python.  Iterate the collection directly, and use `enumerate` or `zip` when you also need an index or a second collection.
:::

## `enumerate` and `zip`

<CodeSplitter>
  <template #left>

```python
pets = ["Tomi", "Rascal", "Puck"]
ages = [3, 5, 2]

for i, pet in enumerate(pets):
    print(i, pet)

for pet, age in zip(pets, ages, strict=True):
    print(pet, age)
```

  </template>
  <template #right>

```csharp
string[] pets = ["Tomi", "Rascal", "Puck"];
int[] ages = [3, 5, 2];

foreach (var (i, pet) in pets.Index()) {
  Console.WriteLine($"{i} {pet}");
}

foreach (var (pet, age) in pets.Zip(ages)) {
  Console.WriteLine($"{pet} {age}");
}
```

  </template>
</CodeSplitter>

[`Enumerable.Index()`](https://learn.microsoft.com/en-us/dotnet/api/system.linq.enumerable.index) arrived in .NET 9.  `zip(..., strict=True)` raises `ValueError` if the lengths differ (3.10+); without it, Python silently stops at the shorter one, like LINQ's `Zip`.

## Comprehensions

A list comprehension is Python's answer to `Where` + `Select`:

<CodeSplitter>
  <template #left>

```python
numbers = [1, 2, 3, 4, 5, 6]

squares = [
    n * n for n in numbers if n % 2 == 0
]
# [4, 16, 36]

# Dict and set comprehensions
{n: n * n for n in numbers[:3]}
{n % 3 for n in numbers}
```

  </template>
  <template #right>

```csharp
int[] numbers = [1, 2, 3, 4, 5, 6];

var squares = numbers
  .Where(n => n % 2 == 0)
  .Select(n => n * n)
  .ToList();
// [4, 16, 36]

// Dictionary and set
numbers.Take(3).ToDictionary(n => n, n => n * n);
numbers.Select(n => n % 3).ToHashSet();
```

  </template>
</CodeSplitter>

::: tip Idiomatic Python: comprehensions beat `map` and `filter`
Python has `map()` and `filter()`, and they take lambdas, so they look like LINQ.  Do not write `list(map(lambda n: n * n, filter(lambda n: n % 2 == 0, numbers)))`.  The comprehension is shorter, faster, and reads left to right.  `ruff` can flag the lambda forms too (the `C4` rules).
:::

Swap the square brackets for parentheses and you get a *generator expression*, which is lazy just like deferred LINQ:

```python
lazy = (n * n for n in numbers)  # Nothing computed yet
next(lazy)  # 1
sum(lazy)  # 90 (the remaining five)
```

More on lazy sequences in [Iterators and Enumerables](../intermediate/iterators-enumerables.md) and [Generators and Yield](../advanced/generators-yield.md).

## `while` and `do-while`

Python has `while` but no `do-while`.  Loop forever and `break` at the end instead:

<CodeSplitter>
  <template #left>

```python
count = 0

while count < 10:
    count += 1  # There is no ++

while True:  # do-while
    count += 1
    if count >= 20:
        break
```

  </template>
  <template #right>

```csharp
var count = 0;

while (count < 10) {
  count++;
}

do {
  count++;
} while (count < 20);
```

  </template>
</CodeSplitter>

## `for-else`

This one is unique to Python.  The `else` on a loop runs when the loop finished *without* hitting `break`.  C# has no equivalent; use a flag or `Any`.

<CodeSplitter>
  <template #left>

```python
for entry in entries:
    if entry == "Zed":
        break
else:
    print("No Zed found")
```

  </template>
  <template #right>

```csharp
if (!entries.Contains("Zed")) {
  Console.WriteLine("No Zed found");
}
```

  </template>
</CodeSplitter>

::: info
Many Python teams avoid `for-else` because it reads oddly.  An `any(...)` call or a small helper function is usually clearer.
:::

## Labeled Loops

Like JavaScript, [C# 15](https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-15#labeled-break-and-continue) can break or continue an outer loop by label.  Python has no labels.  Put the nested loops in a function and `return` to leave both, or `break` the inner loop when that is enough.

<CodeSplitter>
  <template #left>

```python
def scan() -> None:
    for row in [1, 2, 3]:
        for column in [1, 2, 3]:
            if column == 2:
                break  # continue outer
            if row == 3:
                return  # break outer
            print(f"{row}, {column}")
```

  </template>
  <template #right>

```csharp
outer: foreach (var row in new[] { 1, 2, 3 }) {
  foreach (var column in new[] { 1, 2, 3 }) {
    if (column == 2) continue outer;
    if (row == 3) break outer;
    Console.WriteLine($"{row}, {column}");
  }
}
```

  </template>
</CodeSplitter>

Both print `1, 1` and `2, 1`.

## Iterators and Enumerables

These are broken out into their own section: [Iterators and Enumerables](../intermediate/iterators-enumerables.md).
