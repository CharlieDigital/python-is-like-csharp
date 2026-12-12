# Extension Methods

In C#, **extension methods** add methods to an existing type without touching its source.  You write them in a static class, mark the first parameter with `this`, and call them as if they were part of the type.  This is how LINQ works: `Where()` and `Select()` are extension methods on `IEnumerable<T>`.

***Python has no extension methods.***  There is no syntax for "add a method to a class I don't own and make it look native".  What Python *does* have is a different set of tools that cover the same use cases, and one tool you should leave alone: **monkey-patching**, which means assigning a new attribute to someone else's class at runtime.  JavaScript developers do this with `Array.prototype`.  Python allows it on your own classes, forbids it on built-ins like `str` and `list`, and every type checker will tell you it is a bad idea.

::: tip Idiomatic Python: write a function
When a C# developer would write an extension method, a Python developer writes a **plain function** in a module and imports it.  The call looks like `print_person(ada)` instead of `ada.Print()`.  You lose the dot-completion in the editor.  You gain explicit imports (you can see where every helper came from), no global side effects, and full type checking.
:::

## Basics

<CodeSplitter>
  <template #left>

```python
from dataclasses import dataclass

# Class definition
@dataclass(frozen=True)
class Person:
    first_name: str
    last_name: str

# A plain function in your own module
def print_person(person: Person) -> None:
    print(
        f"{person.first_name} "
        f"{person.last_name}"
    )

ada = Person("Ada", "Lovelace")
print_person(ada)  # "Ada Lovelace"
```

  </template>
  <template #right>

```csharp
// Class definition
public record Person(
  string FirstName,
  string LastName
);

// Extend with additional methods
public static class PersonExtension {
  public static void Print(this Person p) {
    Console.WriteLine(
      $"{p.FirstName} {p.LastName}"
    );
  }
}

var ada = new Person("Ada", "Lovelace");
ada.Print(); // "Ada Lovelace"
```

  </template>
</CodeSplitter>

Both let you add behavior without editing `Person`.  The C# version reads like a method call.  The Python version is a function call.

## Monkey-Patching: Don't

Here is the literal Python translation of the JavaScript `prototype` trick:

```python
@dataclass
class Person:
    first_name: str
    last_name: str

def print_person(self: Person) -> None:
    print(f"{self.first_name} {self.last_name}")

# 🚫 Works at runtime, but don't do this
setattr(Person, "print", print_person)

ada = Person("Ada", "Lovelace")
getattr(ada, "print")()  # "Ada Lovelace"
```

It runs.  It is still an anti-pattern:

- **Type checkers cannot see it.**  `ada.print()` is an error in `ty` and `mypy`, so you end up with `getattr(...)` or `# type: ignore` (note that we had to use `getattr` above to get the example to pass `ty`).
- **It is global.**  Every module in the process now sees the patched class, and the result depends on import order.
- **It collides.**  If the library adds a `print` method in a later release, one of the two wins and nothing tells you.
- **Built-ins are protected on purpose.**  CPython refuses to patch the built-in types:

```python
setattr(str, "shout", lambda self: self.upper() + "!")
# TypeError: cannot set 'shout' attribute of immutable type 'str'
```

::: info The one good use of monkey-patching
Tests.  pytest's [`monkeypatch` fixture](https://docs.pytest.org/en/stable/how-to/monkeypatch.html) and `unittest.mock.patch` replace attributes *temporarily* and undo the change when the test ends.  That is the same idea as swapping a dependency in a TUnit test, and it is covered in [Unit Testing](./unit-testing.md).
:::

## When You Own the Class

If you own the class, you do not need an extension method at all.  Add the method.  Or, if several classes need the same behavior, write a **mixin**:

```python
class PrintMixin:
    """Adds `print_me()` to any class with a `__str__`."""

    def print_me(self) -> None:
        print(self)

@dataclass(frozen=True)
class Person(PrintMixin):
    first_name: str
    last_name: str

    @property
    def display_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def __str__(self) -> str:
        return self.display_name

ada = Person("Ada", "Lovelace")
ada.print_me()  # "Ada Lovelace"
```

A mixin is a class with no state of its own that you inherit from to pick up methods.  Python supports multiple inheritance, so a class can take several mixins.  Use them for small, focused behavior (`__str__`, serialization helpers).  Keep them rare.  Deep mixin trees are hard to follow, and a plain function or composition is usually clearer.

## Interfaces

C# goes further and lets you write an extension method on an **interface**, so every implementer gets it.  The Python equivalent is a function typed against a `Protocol`.  A `Protocol` is a structural type: any class with the right attributes qualifies, with no base class and no declaration.

<CodeSplitter>
  <template #left>

```python
from typing import Protocol

class Named(Protocol):
    @property
    def first_name(self) -> str: ...
    @property
    def last_name(self) -> str: ...

@dataclass(frozen=True)
class Person:  # 👈 No base class needed
    first_name: str
    last_name: str

# Note the Protocol here instead 👇
def print_named(contact: Named) -> None:
    print(
        f"{contact.first_name} "
        f"{contact.last_name}"
    )

print_named(Person("Ada", "Lovelace"))
```

  </template>
  <template #right>

```csharp
public interface IContact {
  string FirstName { get; }
  string LastName { get; }
}

public record Person(
  string FirstName,
  string LastName
) : IContact; // 👈 Must declare it

public static class ContactExtension {
  // Note the interface here instead 👇
  public static void Print(this IContact c) {
    Console.WriteLine(
      $"{c.FirstName} {c.LastName}"
    );
  }
}

new Person("Ada", "Lovelace").Print();
```

  </template>
</CodeSplitter>

The `Protocol` is the better deal here: `Person` does not have to know the protocol exists.  A C# class must declare `: IContact`.  This is structural typing, and `ty` checks it before you run anything.

## Extension Members

C# 14 and .NET 10 introduced [extension members](https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-14#extension-members): properties as well as methods, declared in an `extension(...)` block.  They are useful with third party types and with your own types where you only want to add behavior to one area of the app.

<CodeSplitter>
  <template #left>

```python
@dataclass(frozen=True)
class Contact:
    first_name: str
    last_name: str

# A function, since we can't add a property
# to a class we don't own
def display_name(contact: Named) -> str:
    return (
        f"{contact.first_name} "
        f"{contact.last_name}"
    )

contact = Contact("Didi", "Cheng")
print(display_name(contact))
# "Didi Cheng"
```

  </template>
  <template #right>

```csharp
var contact = new Contact("Didi", "Cheng");
Console.WriteLine(contact.DisplayName);

public record Contact(
  string FirstName,
  string LastName
);

// 👇 Define one or more extension members
public static class ContactExtensions {
  extension(Contact contact) {
    public string DisplayName =>
      $"{contact.FirstName} {contact.LastName}";
  }
}
```

  </template>
</CodeSplitter>

If you own `Contact`, skip the function and write an `@property` on the class.  That is the Python way to get `contact.display_name`.

In some cases, you may want the extension members visible only inside a single file so you do not pollute the general namespace.  In C# you use `file`:

```csharp
// 👇 Note the use of `file` here
file static class ContactExtensions {
  extension(Contact contact) {
    public string DisplayName =>
      $"{contact.FirstName} {contact.LastName}";
  }
}
```

Python has no `file` visibility, but it has a convention that works well.  Prefix the function with an underscore (`_display_name`) and leave it out of `__all__`.  Linters and IDEs treat it as private to the module.

### Extension Indexers

C# 15 adds [extension indexers](https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-15#extension-indexers) to the `extension` block.  That means you can bolt `[]` access onto a type that never had it.

```csharp
public static class SequenceExtensions {
  extension(IEnumerable<int> sequence) {
    public int this[int index] => sequence.ElementAt(index);
  }
}

var doubled = new[] { 10, 20, 30 }.Select(n => n * 2);
Console.WriteLine(doubled[1]); // 40
```

::: warning That `[]` looks cheaper than it is
A general `IEnumerable<T>` has no random access, so `sequence[1]` walks the sequence from the start (O(n)), and a lazy query runs again on every call.  Use this on types that can index cheaply, or materialize with `.ToList()` before looping with an index.
:::

Python cannot add `[]` to a type you don't own, because `__getitem__` is looked up on the class itself.  The honest alternative is to **be explicit about the cost**: a generator has no index, so convert it with `list()` or use `itertools.islice` / the `nth()` recipe from the [itertools docs](https://docs.python.org/3/library/itertools.html#itertools-recipes).

```python
from itertools import islice

doubled = (n * 2 for n in [10, 20, 30])
print(next(islice(doubled, 1, None)))  # 40
```

## Dispatch on Type with `singledispatch`

There is one more Python tool that people reach for when they miss extension methods: [`functools.singledispatch`](https://docs.python.org/3/library/functools.html#functools.singledispatch).  It lets you write one function and register a separate implementation for each type of the first argument.  Other modules can register new types later, so it works with classes you don't own.

<CodeSplitter>
  <template #left>

```python
from functools import singledispatch

@singledispatch
def describe(value: object) -> str:
    return f"something: {value}"

@describe.register
def _(value: int) -> str:
    return f"the number {value}"

@describe.register
def _(value: Person) -> str:
    return f"the person {value.first_name}"

print(describe(42))  # "the number 42"
print(describe(ada))  # "the person Ada"
print(describe(3.14))  # "something: 3.14"
```

  </template>
  <template #right>

```csharp
string Describe(object value) => value switch {
  int n => $"the number {n}",
  Person p => $"the person {p.FirstName}",
  _ => $"something: {value}"
};

Console.WriteLine(Describe(42));
// "the number 42"
Console.WriteLine(Describe(ada));
// "the person Ada"
Console.WriteLine(Describe(3.14));
// "something: 3.14"
```

  </template>
</CodeSplitter>

The C# `switch` expression is *closed*: you edit the one method to add a case.  `singledispatch` is *open*: any module can call `describe.register` for its own type.  That makes it closer to a plug-in point than to an extension method.  Use it sparingly, because dispatch on runtime types can hide where a behavior comes from.

## Summary Table

| You want to...                        | C#                          | Python                                     |
| ------------------------------------- | --------------------------- | ------------------------------------------ |
| Add a helper for a type you don't own | Extension method            | A plain function in a module               |
| Add a helper for every implementer    | Extension on an interface   | A function typed with a `Protocol`         |
| Add a property to a type you don't own | `extension(T t) { ... }`   | A function (no way to add a property)      |
| Add behavior to your own class        | Method or default interface method | A method, `@property`, or a mixin   |
| Pick an implementation by type        | `switch` expression         | `functools.singledispatch`                 |
| Patch a class at runtime              | (not possible)              | Possible, but don't (except in tests)      |

The runnable Python files are in [`src/python/scripts/intermediate/extension_methods/`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/python/scripts/intermediate/extension_methods).  The C# side is [`extension-members.cs`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/csharp/fileapps/intermediate/extension-methods/extension-members.cs).
