# Generics

Generics let you write a class or function once while preserving the relationship between its input and output types. A `Box[str]` describes a box of strings, while a `Box[int]` describes a box of integers. A type checker can catch a mix-up before the program runs.

Python's PEP 695 syntax puts type parameters after the name, as in `def first[T](...)` or `class Box[T]`. These annotations guide static checkers; they do not enforce the parameter type on instances at runtime. Some type objects retain metadata: for example, `typing.get_args(Box[str])` can retrieve `str`, but an ordinary `Box[str]` instance does not enforce that argument.

C# generics are *reified*: the CLR knows the constructed type at runtime, and generic code can inspect `typeof(T)`. The runtime specializes generic code for value types, so a `List<int>` stores integers without boxing each one. Python's type hints and C#'s runtime checks therefore offer different guarantees, even when the declarations look similar.

## Generic Classes

<CodeSplitter>
  <template #left>

```python{1,2,5}
class Box[T]:
    def __init__(self, value: T) -> None:
        self.value = value

    def get(self) -> T:
        return self.value

box = Box("Ada")
print(box.get())  # Ada
```

  </template>
  <template #right>

```csharp{1,2}
class Box<T>(T value) {
  public T Get() => value;
}

var box = new Box<string>("Ada");
Console.WriteLine(box.Get()); // Ada
```

  </template>
</CodeSplitter>

`ty` infers `Box[str]` from the Python constructor call. The C# constructor names the type argument explicitly. In both cases, the return type of `get` follows the type of the value supplied to the box.

This is different from accepting `object`: a generic keeps the connection between the argument and the return value. You do not need to cast the result back to a string.

### Bounds

Sometimes you need to call a method on the value. A bound tells the checker which operations are available while preserving the more specific type passed by the caller.

<CodeSplitter>
  <template #left>

```python{5}
class MobileDevice:
    def reboot(self) -> None:
        print("Rebooting")

class Fixer[T: MobileDevice]:
    def __init__(self, device: T) -> None:
        self.device = device

    def fix(self) -> None:
        self.device.reboot()
```

  </template>
  <template #right>

```csharp{5-6}
class MobileDevice {
  public void Reboot() =>
    Console.WriteLine("Rebooting");
}
class Fixer<T>(T device)
  where T : MobileDevice {
  public void Fix() => device.Reboot();
}
```

  </template>
</CodeSplitter>

`T: MobileDevice` is an upper bound in Python. `where T : MobileDevice` is the C# constraint. A `Fixer[AndroidPhone]` retains the more specific type, provided `AndroidPhone` derives from `MobileDevice`.

For a repository, the same pattern looks like `class Repo[T: Entity]:`. Python can also use a `Protocol` as a bound when callers only need to provide a particular set of methods, without inheriting a common base class.

## Generic Functions

<CodeSplitter>
  <template #left>

```python{1}
def first[T](items: list[T]) -> T:
    return items[0]

name = first(["Ada", "Alan"])
print(name)  # Ada
```

  </template>
  <template #right>

```csharp{1}
T First<T>(List<T> items) {
  return items[0];
}

var names = new List<string> { "Ada", "Alan" };
var name = First(names);
Console.WriteLine(name); // Ada
```

  </template>
</CodeSplitter>

A type checker infers `str` for `name`, and the C# compiler infers `string`. Both examples require a nonempty list; the type parameter does not prove that an element exists.

A function can also have a bound, such as `def fix[T: MobileDevice](device: T) -> T:`. If the function returns the device, callers keep the specific subtype rather than getting only `MobileDevice` back.

## What Happens at Runtime?

Python's type arguments primarily guide static checking. An instance created as `Box[int](1)` still has `Box` as its runtime class, and annotations do not stop someone from assigning a string to its value. Generic aliases retain some introspection metadata, but they are not runtime validation of the contents.

C# generics are *reified*: `List<int>` and `List<string>` carry their constructed type arguments at runtime. A `List<int>` cannot accept a string through its typed `Add` method. Generic collections also avoid boxing each `int` merely to store it as `object`.

::: tip Validate data at the boundary
Python annotations are not a replacement for runtime validation. When data comes from a request or an external service, validate it with a Pydantic model before passing it into typed application code.
:::

## Run the Examples

The scripts in [`src/python/scripts/basics/generics/`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/python/scripts/basics/generics) show generic classes, functions, and runtime behavior.

```shell
uv run python src/python/scripts/basics/generics/generic_class.py
uv run python src/python/scripts/basics/generics/generic_function.py
uv run python src/python/scripts/basics/generics/type_erasure.py
```
