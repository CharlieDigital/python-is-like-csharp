# Classes and Types

Classes in Python and C# share the same basic structure: a blueprint for objects with data, methods, and constructors.  C# uses `class` and declares members with explicit types and access modifiers (`public`, `private`).  Python uses `class` too, but there are no access modifiers (a leading underscore, `_name`, is a convention) and the constructor is a method called `__init__`.  With `ty` checking your annotations, Python gets much of the compile-time safety that C# has built in.

C# **primary constructors** let you define the constructor parameters right on the class declaration (`class Person(string name) { }`).  Python has no direct equivalent for regular classes, but `@dataclass` gets very close: you list the fields once and Python writes `__init__`, `__repr__`, and `__eq__` for you.

C# **record classes** (`record Person(string Name, int Age);`) are immutable-by-default types with value-based equality, `ToString()`, `with` expressions, and deconstruction.  The Python counterparts are `@dataclass(frozen=True)` for plain data and Pydantic's `BaseModel` when the data comes from outside your process (JSON, config, request bodies) and needs validation.

::: info Python 3.15
Every Python example here uses modern syntax (`str | None`, PEP 695 `type` aliases, `typing.override`) and passes `ty` and `ruff`.
:::

## Basic Classes

<CodeSplitter>
  <template #left>

```python{2-6,8-10}
class Person:
    def __init__(
        self, first_name: str, last_name: str
    ) -> None:
        self._first = first_name
        self._last = last_name

    @property
    def display_name(self) -> str:
        return f"{self._first} {self._last}"

    def notify(self) -> None:
        cls = type(self).__name__
        print(
            f"Notified {cls}: {self.display_name}"
        )

frankie = Person("Frank", "Sinatra")
frankie.notify()
# "Notified Person: Frank Sinatra"
```

  </template>
  <template #right>

```csharp{1-4,6-7}
class Person(
  string firstName,
  string lastName
) {
  // 👇 Property accessor as a lambda
  public string DisplayName =>
    $"{firstName} {lastName}";

  public void Notify() {
    Console.WriteLine(
      $"Notified {nameof(Person)}: {DisplayName}"
    );
  }
}

var frankie = new Person("Frank", "Sinatra");
frankie.Notify();
// "Notified Person: Frank Sinatra"
```

  </template>
</CodeSplitter>

::: tip
In Python, `self` is **not optional**.  Every method declares it as the first parameter, and every field access goes through it (`self._first`).  In C#, `this` is implied inside the class.  There is also no `nameof`; use `type(self).__name__` or `Person.__name__`.
:::

A few things to call out in the C# example:

- A **primary constructor** defines the class and its parameters in one place.  The parameters are captured and available throughout the class body.
- Property accessors like `DisplayName` can be defined with a lambda (`=>`).  Python uses the `@property` decorator for the same job (callers write `frankie.display_name`, no parentheses).
- `nameof(Person)` avoids a magic string when you reference a class, method, or property by name.

::: tip Idiomatic Python: reach for `@dataclass` first
Writing `__init__` by hand and copying every parameter into `self` is the Python version of boilerplate.  When a class is mostly *data*, use `@dataclass` and list the fields:

```python
from dataclasses import dataclass

@dataclass
class Person:
    first_name: str
    last_name: str

    @property
    def display_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
```

You get `__init__`, a readable `__repr__` (`Person(first_name='Frank', ...)`), and `__eq__` for free.  Save the hand-written `__init__` for classes with real setup logic.
:::

## Inheriting Classes

<CodeSplitter>
  <template #left>

```python{6,10}
class MobileDevice:
    def call(self, recipient: int) -> None:
        print(f"Calling: {recipient}")


class AndroidPhone(MobileDevice):
    pass


class ApplePhone(MobileDevice):
    pass


pixel = AndroidPhone()
pixel.call(1234567)  # "Calling: 1234567"

iphone = ApplePhone()
iphone.call(1234567)  # "Calling: 1234567"
```

  </template>
  <template #right>

```csharp{7,9}
class MobileDevice {
  public void Call(int recipient) {
    Console.WriteLine($"Calling: {recipient}");
  }
}

class AndroidPhone : MobileDevice { }

class ApplePhone : MobileDevice { }

var pixel = new AndroidPhone();
pixel.Call(1234567); // "Calling: 1234567"

var iphone = new ApplePhone();
iphone.Call(1234567); // "Calling: 1234567"
```

  </template>
</CodeSplitter>

A Python class with nothing in it still needs a body, so `pass` (or `...`) stands in for `{ }`.  Python also has no `new`: calling the class creates the instance.

::: warning Python allows multiple inheritance
C# lets a class inherit from exactly one base class (plus any number of interfaces).  Python lets you list several: `class C(A, B)`.  Method lookup follows the *method resolution order* (MRO), which `C.__mro__` will show you.  It works, and it's how mixins are built, but I'd keep it to one real base class plus small mixins.  We'll see the mixin pattern in [Extension Methods](../intermediate/extension-methods.md).
:::

## Interfaces

Interfaces in C# define contracts that implementing classes have to fulfill, and a class can implement many of them (e.g. `IMobileDevice`, `IFoldingDevice`).  The Python equivalent is a [`Protocol`](https://typing.python.org/en/latest/spec/protocol.html).

There's one big difference.  C# interfaces are **nominal**: a class must say `: IMobileDevice` to count.  Python protocols are **structural**: if the class has a matching `call` method, the type checker accepts it, no declaration needed.  It's duck typing that `ty` can verify.

<CodeSplitter>
  <template #left>

```python{1-2,6,11}
class MobileDevice(Protocol):
    def call(self, recipient: int) -> None: ...


# 👇 No base class, no `implements`
class AndroidPhone:
    def call(self, recipient: int) -> None:
        print(f"Android: {recipient}")


class ApplePhone:
    def call(self, recipient: int) -> None:
        print(f"Apple: {recipient}")


def dial(device: MobileDevice) -> None:
    device.call(1234567)

dial(AndroidPhone())  # "Android: 1234567"
dial(ApplePhone())  # "Apple: 1234567"
```

  </template>
  <template #right>

```csharp{1-2,6,12}
interface IMobileDevice {
  void Call(int recipient);
}

// 👇 Must declare `: IMobileDevice`
class AndroidPhone : IMobileDevice {
  public void Call(int recipient) {
    Console.WriteLine($"Android: {recipient}");
  }
}

class ApplePhone : IMobileDevice {
  public void Call(int recipient) {
    Console.WriteLine($"Apple: {recipient}");
  }
}

void Dial(IMobileDevice device) {
  device.Call(1234567);
}

Dial(new AndroidPhone()); // "Android: 1234567"
Dial(new ApplePhone()); // "Apple: 1234567"
```

  </template>
</CodeSplitter>

::: tip Protocol or ABC?
Use a `Protocol` when you want to accept *anything shaped right* (including classes you don't own, like a third-party client with a `.close()` method).  Use an `ABC` (next section) when you want an explicit family tree and shared code.  Add `@runtime_checkable` to a protocol if you need `isinstance(x, MobileDevice)` at runtime; note that it only checks that the methods *exist*, not their signatures.
:::

## Abstract Classes

Like interfaces, abstract classes define contracts, but they can also provide base implementations.  In Python, subclass `ABC` and mark the required methods with `@abstractmethod`.

If you want an abstract base class with a *fixed* set of subclasses, C# 15 has `closed` hierarchies; see [Unions and Closed Hierarchies](./unions-and-closed-hierarchies.md#closed-hierarchies-closed).

<CodeSplitter>
  <template #left>

```python{1,5-6,8}
class MobileDevice(ABC):
    def call(self, recipient: int) -> None:
        print(f"Calling: {recipient}")

    @abstractmethod
    def power_on(self) -> None: ...

    def connect_cable(self) -> None:
        print("Connecting USB-C")


class AndroidPhone(MobileDevice):
    @override
    def power_on(self) -> None:
        print("Powering Android on")


class ApplePhone(MobileDevice):
    def __init__(self, version: int) -> None:
        self._version = version

    @override
    def power_on(self) -> None:
        print("Powering Apple on")

    @override
    def connect_cable(self) -> None:
        if self._version < 15:
            print("Connecting Lightning")
        else:
            print("Connecting USB-C")


pixel = AndroidPhone()
pixel.power_on()  # "Powering Android on"
pixel.connect_cable()  # "Connecting USB-C"

iphone = ApplePhone(14)
iphone.power_on()  # "Powering Apple on"
iphone.connect_cable()  # "Connecting Lightning"
```

  </template>
  <template #right>

```csharp{1,6,8}
abstract class MobileDevice {
  public void Call(int recipient) {
    Console.WriteLine($"Calling: {recipient}");
  }

  public abstract void PowerOn();

  public virtual void ConnectCable() {
    Console.WriteLine("Connecting USB-C");
  }
}

class AndroidPhone : MobileDevice {
  public override void PowerOn() {
    Console.WriteLine("Powering Android on");
  }
}

class ApplePhone(int version) : MobileDevice {
  // 👆 Using primary constructor

  public override void PowerOn() {
    Console.WriteLine("Powering Apple on");
  }

  public override void ConnectCable() {
    if (version < 15) {
      Console.WriteLine("Connecting Lightning");
    } else {
      Console.WriteLine("Connecting USB-C");
    }
  }
}

var pixel = new AndroidPhone();
pixel.PowerOn(); // "Powering Android on"
pixel.ConnectCable(); // "Connecting USB-C"

var iphone = new ApplePhone(14);
iphone.PowerOn(); // "Powering Apple on"
iphone.ConnectCable(); // "Connecting Lightning"
```

  </template>
</CodeSplitter>

A few notes on what the Python side does differently:

- **Every method is virtual.**  There's no `virtual` keyword; any method can be overridden unless you mark it `@final` (the `sealed` equivalent).
- **`@override`** (from `typing`, Python 3.12+) is the counterpart of C#'s `override` keyword.  It's optional at runtime, but `ty` will flag an `@override` method that doesn't actually override anything, which catches typos and renames.
- **The abstract check happens at instantiation.**  `MobileDevice()` raises `TypeError: Can't instantiate abstract class ...` at runtime, and `ty` flags it before you run anything.  Note that an `ABC` with *no* abstract methods can still be instantiated.

## Record Classes

C# [record classes](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/record) give immutability and value equality through positional properties in the constructor (we won't cover `record struct` here).  A frozen `@dataclass` is the closest Python match.

<CodeSplitter>
  <template #left>

```python{1,14,17,19}
@dataclass(frozen=True)
class Contact:
    first_name: str
    last_name: str

    @property
    def display_name(self) -> str:
        parts = (self.first_name, self.last_name)
        return " ".join(parts)


alan = Contact("Alan", "Turing")

alan.first_name = "Allen"
# ❌ Error: cannot assign (ty + runtime)

alan = replace(alan, first_name="Al")  # ✅

first, last = astuple(alan)  # Unpack

print(alan.display_name)  # "Al Turing"

al = Contact("Al", "Turing")
print(al == alan)  # True
```

  </template>
  <template #right>

```csharp{1-4,11,14,16}
record Contact(
  string FirstName,
  string LastName
) {
  public string DisplayName =>
    $"{FirstName} {LastName}";
};

var alan = new Contact("Alan", "Turing");

alan.FirstName = "Allen";
// ❌ Error: cannot modify a record

alan = alan with { FirstName = "Al" }; // ✅

var (first, last) = alan; // Deconstruct

Console.WriteLine(alan.DisplayName);
// "Al Turing"

var al = new Contact("Al", "Turing");
Console.WriteLine(al == alan); // True
```

  </template>
</CodeSplitter>

Notice that last line: the two objects are equal because both records and dataclasses follow value equality rules (a plain Python class compares by identity unless you write `__eq__`).

::: info `replace` and `astuple`
`replace(...)` and `astuple(...)` are both in the `dataclasses` module, and a fuller discussion lives in [Unpacking and Spread](./destructuring-spread.md#copy-with-changes).  Python has no `with` keyword for this; `replace(obj, field=value)` is the idiom.
:::

### Pydantic: records with validation

A frozen dataclass trusts its inputs: `Contact("Ada", 42)` is a type error for `ty`, but Python won't stop you at runtime.  When data crosses a process boundary (HTTP, JSON, env vars), use a Pydantic `BaseModel` instead.  It validates and coerces on the way in:

```python{4,10,13}
from pydantic import BaseModel, ConfigDict, ValidationError

class ContactModel(BaseModel):
    model_config = ConfigDict(frozen=True)  # 👈 Immutable

    first_name: str
    last_name: str

ada = ContactModel(first_name="Ada", last_name="Lovelace")
ada.model_copy(update={"first_name": "Augusta"})  # 👈 `with`

try:
    ContactModel.model_validate({"first_name": "Ada", "last_name": 42})
except ValidationError as err:
    print(err.error_count())  # 1
```

Here's how the three map to each other:

|Capability|C# `record`|`@dataclass(frozen=True)`|Pydantic `BaseModel`|
|--|--|--|--|
|**Value equality**|Yes|Yes|Yes|
|**Immutable**|Yes (positional props)|`frozen=True`|`ConfigDict(frozen=True)`|
|**Copy with changes**|`with { ... }`|`replace(obj, ...)`|`model_copy(update=...)`|
|**Deconstruct**|`var (a, b) = r`|`astuple(obj)` or `match`|`match` or `model_dump()`|
|**Validates input at runtime**|No (types only)|No (types only)|Yes|
|**JSON in and out**|`System.Text.Json`|Manual (or via Pydantic `TypeAdapter`)|`model_validate_json` / `model_dump_json`|

::: warning
Immutable types have limits when it comes to ORMs.  C# records don't play well with Entity Framework change tracking, and a frozen dataclass is a poor fit for a SQLAlchemy model.  Use immutable types for truly immutable data (DTOs, value objects, messages) and not for your database entities.
:::

We can use these types to emulate `const` to some extent by wrapping our values:

<CodeSplitter>
  <template #left>

```python{1-2,10}
MAX_COST: Final = 5  # ty flags reassignment
MAX_COST += 1  # ❌ Not allowed (by ty)


@dataclass(frozen=True)
class Cost:
    amount: int

cost = Cost(5)
cost.amount += 1  # ❌ Not allowed
```

  </template>
  <template #right>

```csharp{1-2,7}
const int MaxCost = 5;
MaxCost += 1; // ❌ Not allowed

record Cost(int Amount);

var cost = new Cost(5);
cost.Amount += 1; // ❌ Not allowed
```

  </template>
</CodeSplitter>

In both languages, the value is immutable but the *variable* is still rebindable (`cost = new Cost(6)`).  Python's `Final` is only enforced by the type checker; at runtime `MAX_COST += 1` happily succeeds.  C#'s `const` is enforced by the compiler.

## Anonymous Types

C# has [**anonymous types**](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/types/anonymous-types) which are only "shaped" within a scope like a function.  Outside of it, they appear as `object` and aren't terribly useful.  They are good for modelling throwaway data and are used extensively by LINQ.

Python doesn't need them as much, because a `dict` or a one-line dataclass is cheap, but there's a handful of lightweight options:

<CodeSplitter>
  <template #left>

```python{3-6}
from types import SimpleNamespace

contact = SimpleNamespace(
    first_name="Charles",
    last_name="Babbage",
)

print(contact.first_name)  # "Charles"
```

  </template>
  <template #right>

```csharp{1-4}
var contact = new {
  FirstName = "Charles",
  LastName = "Babbage"
};

Console.WriteLine(contact.FirstName);
// "Charles"
```

  </template>
</CodeSplitter>

`SimpleNamespace` is a mutable bag of attributes with no type information (`ty` sees `contact.first_name` as `Any`), so it's fine for scripts and tests but not for shared code.  When you want types, pick based on the shape you need:

|Need|Python|C# analog|
|--|--|--|
|**Quick untyped bag**|`SimpleNamespace(a=1)`|`new { A = 1 }`|
|**Typed, immutable, unpackable**|`class P(NamedTuple): ...`|Named tuple `(A: 1, B: 2)`|
|**Typed shape for JSON/dict data**|`class P(TypedDict): ...`|`Dictionary<string, object>` / DTO|
|**Typed with behavior**|`@dataclass`|`record` or `class`|

```python
class ContactTuple(NamedTuple):
    first_name: str
    last_name: str

class ContactDict(TypedDict):
    first_name: str
    last_name: str

named = ContactTuple("Charles", "Babbage")
typed: ContactDict = {"first_name": "Charles", "last_name": "Babbage"}
```

We'll encounter anonymous types again in [LINQ](../intermediate/linq.md), and tuples in [Tuples](../intermediate/tuples.md).

## Class Detection

<CodeSplitter>
  <template #left>

```python{8-9}
class MobileDevice: ...
class AndroidPhone(MobileDevice): ...
class ApplePhone(MobileDevice): ...

pixel = AndroidPhone()
iphone = ApplePhone()

print(isinstance(pixel, AndroidPhone))  # True
print(isinstance(pixel, MobileDevice))  # True
```

  </template>
  <template #right>

```csharp{8-9}
class MobileDevice { }
class AndroidPhone : MobileDevice { }
class ApplePhone : MobileDevice { }

var pixel = new AndroidPhone();
var iphone = new ApplePhone();

Console.WriteLine(pixel is AndroidPhone); // True
Console.WriteLine(pixel is MobileDevice); // True
```

  </template>
</CodeSplitter>

Python classes are real objects at runtime, so `isinstance` works the way `is` does in C#.  Pass a union (`isinstance(x, Car | Suv)`) or a tuple to test several types at once.  Use `type(x) is Car` when you need the *exact* type (the `x.GetType() == typeof(Car)` equivalent).

Python's structural `match` statement can also check types and pull out attributes in one go, a lot like C#'s `switch` expression with type patterns:

<CodeSplitter>
  <template #left>

```python{9-17}
class MobileDevice: ...
class AndroidPhone(MobileDevice): ...

class ApplePhone(MobileDevice):
    def __init__(self, version: int) -> None:
        self.version = version

def check_device(device: MobileDevice) -> str:
    match device:
        case AndroidPhone():
            return "Android phone"
        case ApplePhone(version=v) if v >= 15:
            return "Apple phone with USB-C"
        case ApplePhone():
            return "Apple phone with Lightning"
        case _:
            return "Mobile device"

check_device(ApplePhone(16))
# "Apple phone with USB-C"
```

  </template>
  <template #right>

```csharp{9-15}
class MobileDevice { }
class AndroidPhone : MobileDevice { }

class ApplePhone(int version) : MobileDevice {
  public int Version { get; } = version;
}

string CheckDevice(MobileDevice device) =>
  device switch {
    AndroidPhone => "Android phone",
    ApplePhone and { Version: >= 15 } =>
      "Apple phone with USB-C",
    ApplePhone => "Apple phone with Lightning",
    _ => "Mobile device"
  };

CheckDevice(new ApplePhone(16));
// "Apple phone with USB-C"
```

  </template>
</CodeSplitter>

In Python, `case ApplePhone(version=v) if v >= 15` matches the type, binds the attribute to `v`, and then applies the guard.  C# folds the condition into the pattern itself (`{ Version: >= 15 }`).  Both read very well, and both let you skip a chain of `if isinstance(...)` checks.

::: tip Idiomatic Python: prefer polymorphism, then `match`
A long `isinstance` chain is a sign that behavior wants to live on the classes (`device.describe()`).  When you can't edit the classes, or when the data is a closed set of variants, `match` is the clean choice.  In the [reflection](../advanced/reflection.md) section, we'll look at inspecting type metadata at runtime.
:::

## Type Unions

Python's type system has always supported unions (`int | str`), but they're a *type checker* concept: `ty` knows about them, and at runtime you only have the actual objects.  C# 15 (.NET 11) adds [native type unions](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/union) which ***carry the type information at runtime*** and give you compiler-checked exhaustive `switch` expressions.

<CodeSplitter>
  <template #left>

```python{18}
class TrainType(Enum):
    BULLET = auto()
    NORMAL = auto()

@dataclass(frozen=True)
class Car:
    num_seats: int

@dataclass(frozen=True)
class Scooter:
    electric: bool

@dataclass(frozen=True)
class Train:
    type: TrainType

# 👇 A PEP 695 type alias
type TransitOption = Car | Scooter | Train

def choose_transit(n: int) -> TransitOption:
    if n == 1:
        return Scooter(electric=False)
    if n < 5:
        return Car(5)
    if n < 7:
        return Car(8)
    return Train(TrainType.BULLET)
```

  </template>
  <template #right>

```csharp{8-10}
enum TrainType { Bullet, Normal }

record Car(int NumSeats);
record Scooter(bool Electric);
record Train(TrainType Type);

// 👇 Native union; no tags needed
public union TransitOption(
  Car, Scooter, Train
);

TransitOption ChooseTransit(int n) {
  if (n == 1) return new Scooter(false);
  if (n < 5) return new Car(5);
  if (n < 7) return new Car(8);
  return new Train(TrainType.Bullet);
}
```

  </template>
</CodeSplitter>

Because the types are real classes, we can use them with `match` (and `ty` tells us if we forget a case when we end with `assert_never`):

```python
match choose_transit(5):
    case Car(num_seats=seats):
        print(f"Car with {seats} seats")
    case Scooter(electric=electric):
        print(f"Scooter is electric: {electric}")
    case Train(type=kind):
        print(f"Train type: {kind.name}")
    case unreachable:
        assert_never(unreachable)  # "Car with 8 seats"
```

C# unions also come in generic flavors (`Option<T>`), play well with `null` and `default`, and have a sibling feature for cases that share a base type (`closed` hierarchies).  Check out [Unions and Closed Hierarchies](./unions-and-closed-hierarchies.md) for the deep dive, including Pydantic discriminated unions for JSON.

::: info Stuck on .NET 10 or earlier?
Before C# 15, the way to get unions was a package: [OneOf](https://github.com/mcintyre321/OneOf) or [dunet](https://github.com/domn1995/dunet).  Both still work, but on .NET 11 I'd reach for the native `union`.
:::

## Run the Examples

Each snippet on this page has a runnable Python script (`uv run python <file>`) and a C# file-based app (`dotnet run <file>.cs`, .NET 11 SDK; see [Getting Started](../getting-started.md)):

|Python|What it shows|
|--|--|
|[`basic_class.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/classes/basic_class.py)|`__init__`, `@property`, and the `@dataclass` shortcut|
|[`inheritance.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/classes/inheritance.py)|Subclassing `MobileDevice`|
|[`protocols.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/classes/protocols.py)|`Protocol` (structural typing)|
|[`abstract_classes.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/classes/abstract_classes.py)|`ABC`, `@abstractmethod`, `@override`|
|[`data_classes.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/classes/data_classes.py)|Frozen dataclass, `replace`, Pydantic `BaseModel`|
|[`const_wrapper.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/classes/const_wrapper.py)|`Final` and frozen wrappers|
|[`anonymous_types.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/classes/anonymous_types.py)|`SimpleNamespace`, `TypedDict`, `NamedTuple`|
|[`type_detection.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/classes/type_detection.py)|`isinstance` and `match` class patterns|
|[`type_unions.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/classes/type_unions.py)|`type` alias unions with `assert_never`|

The matching C# files live in [`src/csharp/fileapps/basics/classes/`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/csharp/fileapps/basics/classes).
