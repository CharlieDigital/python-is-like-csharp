# Unpacking and Spread

Python and C# both let us take a collection apart and build a new one from existing values. C# also supports [deconstruction](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/functional/deconstruct) for tuples and types that provide a `Deconstruct` method.

Python's assignment unpacking works on *iterables*, not arbitrary object properties. Let's look at the distinction before we start copying objects around.

## Unpacking Assignment

<CodeSplitter>
  <template #left>

```python{3}
ada = ("Ada", "Lovelace")

first, last = ada
print(first)  # Ada
print(last)  # Lovelace
```

  </template>
  <template #right>

```csharp{5}
record Person(
  string FirstName, string LastName
);
var ada = new Person("Ada", "Lovelace");
var (first, last) = ada;
Console.WriteLine(first); // Ada
Console.WriteLine(last); // Lovelace
```

  </template>
</CodeSplitter>

The Python assignment reads two values from the tuple. A positional C# record generates a `Deconstruct` method for its positional properties. Both examples choose new local names independently of the original property names.

Without a starred target, Python requires the number of values to match the number of targets. Too many or too few raises `ValueError` at runtime. C# checks the available deconstruction at compile time.

### Taking Only Part

<CodeSplitter>
  <template #left>

```python{2,5}
ada = ("Ada", "Lovelace")
first, _ = ada

names = ["Ada", "Alan", "Didi"]
first, *rest = names
print(rest)  # ['Alan', 'Didi']
```

  </template>
  <template #right>

```csharp{4}
record Person(
  string FirstName, string LastName
);
var (first, _) = new Person("Ada", "Lovelace");
Console.WriteLine(first); // Ada
```

  </template>
</CodeSplitter>

C#'s `_` is a [discard](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/functional/discards). Python's `_` is an ordinary variable used by convention for a value we do not need. Unlike a discard, it receives the value.

A starred Python target collects the remaining values into a list. It can appear in the middle too: `head, *middle, tail = items`. There can be only one starred target in an assignment.

Python can unpack nested sequences and swap variables without a temporary name:

```python
(x, y), label = ((3, 4), "point")
a, b = 1, 2
a, b = b, a
```

The same syntax is useful in a loop: `for key, value in ages.items():` unpacks each key-value pair.

### Unpacking Objects

::: tip Idiomatic Python: access attributes or match a pattern
Python does **not** support JavaScript object destructuring such as `{ name } = user`. Read the attribute or key directly when you only need one value:

```python
name = user["name"]
match user:
    case {"name": matched_name}:
        print(matched_name)
```

Mapping patterns can select keys without requiring the rest of the mapping to be empty. A failed pattern does not execute its case body. Class patterns can match dataclass attributes too.
:::

A dataclass does not become iterable merely because it has fields. `dataclasses.astuple` converts it to a tuple, while a class pattern matches its attributes without making the object iterable:

```python
from dataclasses import dataclass

@dataclass
class Person:
    first_name: str
    last_name: str

ada = Person("Ada", "Lovelace")
match ada:
    case Person(last_name=surname):
        print(surname)  # Lovelace
```

Adding `__iter__` makes an object unpackable, but it also promises that the object behaves as an iterable. I would not add it just to save a couple of attribute lookups.

### Adding Deconstruction to C# Classes

Tuples and positional records provide deconstruction. For another C# type, add a `Deconstruct` method with `out` parameters:

```csharp{5-11}
class Person {
  public string FirstName { get; init; } = "";
  public string LastName { get; init; } = "";

  public void Deconstruct(
    out string firstName,
    out string lastName
  ) {
    firstName = FirstName;
    lastName = LastName;
  }
}

var ada = new Person {
  FirstName = "Ada", LastName = "Lovelace"
};
var (first, last) = ada;
```

C# can overload `Deconstruct` for different arities. The compiler selects a matching method; it does not automatically select an arbitrary subset of properties.

## Spread

### Collections

<CodeSplitter>
  <template #left>

```python{3}
mine = ["apple", "banana"]
yours = ["orange", "grape"]
ours = [*mine, *yours]
print(", ".join(ours))
```

  </template>
  <template #right>

```csharp{3}
string[] mine = ["apple", "banana"];
string[] yours = ["orange", "grape"];
string[] ours = [..mine, ..yours];
Console.WriteLine(string.Join(", ", ours));
```

  </template>
</CodeSplitter>

Both expressions create a new collection with the elements in order. Python's `*` accepts any iterable and also works in tuple and set displays. C# collection expressions need a target type, here `string[]`.

These are shallow copies: the elements themselves are not cloned. For large inputs that you only need to iterate once, `itertools.chain(mine, yours)` avoids creating a combined list up front. C# can use `Concat` for a similar lazy sequence.

### Objects

Python dictionaries offer the closest analogue to object spread. A merge creates a new dictionary, and the right-hand value wins for duplicate keys.

<CodeSplitter>
  <template #left>

```python{4,5}
ada = {"name": "Ada"}
charles = {"name": "Charles", "nick": "Chuck"}

clone = {**ada}
who = ada | charles
print(who["name"])  # Charles
```

  </template>
  <template #right>

```csharp{5-7}
var ada = new { Name = "Ada" };
var charles = new {
  Name = "Charles", Nick = "Chuck"
};
var who = new {
  charles.Name, charles.Nick
};
```

  </template>
</CodeSplitter>

`{**ada, **charles}` also merges dictionaries. `ada |= other` updates the original dictionary instead. Neither form turns arbitrary object attributes into dictionary keys.

::: info Why be careful with merges?
A later dictionary can silently replace a value from an earlier one. When several inputs contribute the same keys, I find an explicit field assignment easier to review. Both merge forms are shallow, so nested mutable values remain shared.
:::

### Copy With Changes

For typed objects, a dataclass or Pydantic model makes the intended fields visible. C# records support a `with` expression for the same kind of copy.

<CodeSplitter>
  <template #left>

```python{8}
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Person:
    name: str

ada = Person("Ada")
charles = replace(ada, name="Charles")
```

  </template>
  <template #right>

```csharp{3}
record Person(string Name);
var ada = new Person("Ada");
var charles = ada with { Name = "Charles" };
```

  </template>
</CodeSplitter>

`replace` constructs a new dataclass instance, and the C# record copy is shallow. Mutable values referenced by either copy can still be shared.

Pydantic's equivalent is `model.model_copy(update={"name": "Charles"})`. Its update is **not validated**. For untrusted input, validate the merged data with `Model.model_validate({**model.model_dump(), "name": value})` instead.

## Run the Examples

The scripts in [`src/python/scripts/basics/destructuring_spread/`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/python/scripts/basics/destructuring_spread) cover sequence unpacking, object patterns, collection spread, dictionary merging, and typed copies.

```shell
uv run python src/python/scripts/basics/destructuring_spread/unpack_sequences.py
```
