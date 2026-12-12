# Unions and Closed Hierarchies

Python union types (`Car | Scooter | Train`) have been around since 3.10, and Python classes are real objects at runtime, so you can already write `isinstance(x, Car | Scooter)`.  What Python *doesn't* give you is enforcement: the "did I handle every case?" check lives entirely in the type checker (`ty`), and at the API boundary you reach for Pydantic to confirm that incoming JSON really is one of the shapes you claimed.

C# 15 (shipped with .NET 11) closes the remaining gap with two features: [**unions**](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/union) (`union`) and [**closed hierarchies**](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/keywords/closed) (`closed`).  Both keep their type information at runtime and both give you *compiler*-checked exhaustive `switch` expressions.  Check out [what's new in C# 15](https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-15) for the full release notes.

::: info Short on time?
Unrelated types you want to treat as "one of these": use a `union` (Python: a `type` alias of classes).  Variants that share fields and behavior: use a `closed` hierarchy (Python: a base class with `@final` leaves).  There's a [comparison table](#union-or-closed) at the bottom.
:::

## The Python Starting Point

If you've written a lot of JSON-shaped Python, you've probably met the tagged (discriminated) union.  Here it is with `TypedDict` and `Literal`:

```python{2,6,10,13,24-25}
class Scooter(TypedDict):
    kind: Literal["scooter"]
    electric: bool

class Car(TypedDict):
    kind: Literal["car"]
    seats: int

class Train(TypedDict):
    kind: Literal["train"]
    type: Literal["bullet", "normal"]

type TransitOption = Scooter | Car | Train

def describe(transit: TransitOption) -> str:
    match transit["kind"]:
        case "scooter":
            return "Scooter"
        case "car":
            return "Car"
        case "train":
            return "Train"
        case unreachable:
            # 👇 Compile-time trick, AND it raises at runtime
            assert_never(unreachable)
```

It works, but notice the ceremony: the `kind` tag you maintain by hand and the `assert_never` trick for exhaustiveness.  There's one real upside compared to other languages: `typing.assert_never` also *raises* at runtime, so `describe({"kind": "plane"})` blows up with an `AssertionError` instead of quietly returning `None`.  Read more in the [typing docs](https://docs.python.org/3/library/typing.html#typing.assert_never).

::: tip Idiomatic Python: you rarely need the `kind` tag
`TypedDict` has no runtime type, so it needs the tag.  Real classes (dataclasses, Pydantic models) *are* their own tag: `match` and `isinstance` can tell a `Car` from a `Scooter` without a string field.  Reach for tagged dicts only when you're stuck with raw JSON, and even then, see [validating JSON at the boundary](#validating-json-at-the-boundary) for a better way.
:::

## Type Unions (`union`)

A C# `union` declares a type that holds *exactly one* of a fixed list of case types.  The case types can be completely unrelated: no shared base class, no shared interface.  In Python, the same idea is a `type` alias over ordinary classes.

<CodeSplitter>
  <template #left>

```python{13-14}
@dataclass(frozen=True)
class Scooter:
    electric: bool

@dataclass(frozen=True)
class Car:
    seats: int

@dataclass(frozen=True)
class Train:
    type: TrainType

# 👇 One line; no `kind` tags
type TransitOption = Scooter | Car | Train

def choose_transit(
    num_people: int,
) -> TransitOption:
    match num_people:
        case 1:
            return Scooter(electric=True)
        case n if n < 5:
            return Car(5)
        case n if n < 7:
            return Car(8)
        case _:
            return Train(TrainType.BULLET)
```

  </template>
  <template #right>

```csharp{5-8}
record Scooter(bool Electric);
record Car(int Seats);
record Train(TrainType Type);

// 👇 One line; no `kind` tags
public union TransitOption(
  Scooter, Car, Train
);

TransitOption ChooseTransit(int numPeople) =>
  numPeople switch {
    1 => new Scooter(true),
    < 5 => new Car(5),
    < 7 => new Car(8),
    _ => new Train(TrainType.Bullet)
  };
```

  </template>
</CodeSplitter>

Every arm above hands back a plain case type and C# converts it to `TransitOption` implicitly.  The records carry their real type at runtime, so there's no `kind` field to forget or mistype.  Python gets the same effect from plain classes: a `Car` instance is a `Car` instance, tag or no tag.

### Checking and Switching

Pattern matching looks *through* the union to the case inside:

<CodeSplitter>
  <template #left>

```python{3-6,11}
transit = choose_transit(6)

is_big = (
    isinstance(transit, Car)
    and transit.seats == 8
)
print(is_big)  # True

# Or with a class pattern
match transit:
    case Car(seats=8):
        print("big car")
```

  </template>
  <template #right>

```csharp{3-5}
var transit = ChooseTransit(6);

Console.WriteLine(
  transit is Car { Seats: 8 }
); // True
Console.WriteLine(
  transit is Scooter
); // False
```

  </template>
</CodeSplitter>

The `match` statement (or `switch` expression) is where this pays off.  No tag to read; the checker already knows the full list of cases:

<CodeSplitter>
  <template #left>

```python{9-11}
def describe(t: TransitOption) -> str:
    match t:
        case Scooter(electric=e):
            return f"Scooter (electric: {e})"
        case Car(seats=n):
            return f"Car with {n} seats"
        case Train(type=kind):
            return f"{kind.name.title()} train"
        case _:
            # 👇 Type error if a case is missing
            assert_never(t)

describe(choose_transit(7))
# "Bullet train"
```

  </template>
  <template #right>

```csharp{3-6}
string Describe(TransitOption t) =>
  t switch {
    Scooter s =>
      $"Scooter (electric: {s.Electric})",
    Car c => $"Car with {c.Seats} seats",
    Train x => $"{x.Type} train"
    // 👆 No `_` arm needed
  };

Describe(ChooseTransit(7));
// "Bullet train"
```

  </template>
</CodeSplitter>

Leave out the `Train` arm in C# and you get warning [`CS8509`](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/compiler-messages/pattern-matching-warnings) (*the switch expression does not handle all possible values*).  Do the same in Python and `ty` reports `type-assertion-failure` on the `assert_never` line, with the leftover type spelled out for you (`Train & ~Scooter & ~Car`).  Add a fourth case to the union later and every `match` that forgot it lights up.

::: tip Keep the last arm honest
In C#, resist the urge to add `_ =>`: it makes the warning go away and also swallows the *next* case you add.  The Python version of the same discipline is to make the final arm `case _: assert_never(t)` and *never* `case _: return "unknown"`.  The first fails the type check when you add a case; the second hides it.
:::

### `None` instead of `default`

A C# `union` is a struct, which means `default(TransitOption)` is a legal value that holds no case at all.  If it reaches a `switch` with no `null` arm, you get a `SwitchExpressionException` at runtime.  The fix is an explicit `null` arm.

Python doesn't have this problem: there's no hidden "zero value" for a class instance.  A variable holds a `Car`, a `Scooter`, a `Train`, or (if you widen the annotation) `None`, and you can see which in the signature.

<CodeSplitter>
  <template #left>

```python{6-7}
def describe(t: TransitOption | None) -> str:
    match t:
        case Car(seats=n):
            return f"Car with {n} seats"
        # ...other cases
        case None:
            return "Nothing selected"
        case _:
            assert_never(t)

describe(None)  # "Nothing selected"
```

  </template>
  <template #right>

```csharp{4}
string Describe(TransitOption t) => t switch {
  Car c => $"Car with {c.Seats} seats",
  // ...other cases
  null => "Nothing selected"
  // 👆 Handles `default`
};

Describe(default); // "Nothing selected"
```

  </template>
</CodeSplitter>

The compiler won't force the `null` arm on you when all the cases are non-nullable (it compiles fine without it), but if one of the cases *is* nullable, leaving out `null` raises `CS8655`.  Either way, it's the cheaper fix compared to a `_ =>` arm.  More on null handling in [Nulls](./nulls.md).

### Validating JSON at the Boundary

Here's the Python superpower that C# developers usually reach for a serializer to get.  A Pydantic **discriminated union** parses JSON, picks the right class using the tag, and rejects anything that doesn't fit:

```python{13-17,24-25}
class Scooter(BaseModel):
    kind: Literal["scooter"] = "scooter"
    electric: bool

class Car(BaseModel):
    kind: Literal["car"] = "car"
    seats: int

class Train(BaseModel):
    kind: Literal["train"] = "train"
    type: Literal["bullet", "normal"]

# 👇 `discriminator` tells Pydantic which field to read
type TransitOption = Annotated[
    Scooter | Car | Train,
    Field(discriminator="kind"),
]

adapter = TypeAdapter[TransitOption](TransitOption)

transit = adapter.validate_json('{"kind": "car", "seats": 8}')
print(repr(transit))  # Car(kind='car', seats=8)

adapter.validate_json('{"kind": "plane", "seats": 2}')
# ValidationError: union_tag_invalid
```

This is a nice example of the tag earning its keep: at a JSON boundary the *wire format* needs a discriminator, and Pydantic uses it to pick the right case directly (faster than trying each in turn) and to give you precise error messages.  Inside your program, drop back to classes and `match`.

::: tip JSON round-tripping in C#
`System.Text.Json` in .NET 11 understands unions and writes the active case directly.  We'll look at that in [JSON Serialization](../advanced/json-serialization.md).
:::

### Generic Unions

Unions can be generic, so the "maybe a value" shape is a one-liner (a PEP 695 `type` alias with a type parameter in Python):

<CodeSplitter>
  <template #left>

```python{2,8}
@dataclass(frozen=True)
class Some[T]:
    value: T

class Nothing: ...

# 👇 Generic union
type Option[T] = Some[T] | Nothing

def find_contact(
    first_name: str,
) -> Option[Contact]:
    if first_name == "Ada":
        return Some(
            Contact("Ada", "Lovelace")
        )
    return Nothing()
```

  </template>
  <template #right>

```csharp{6-7,9}
record Contact(
  string FirstName,
  string LastName
);

record None;
record Some<T>(T Value);

public union Option<T>(None, Some<T>);

Option<Contact> FindContact(
  string firstName
) => firstName == "Ada"
  ? new Some<Contact>(
      new Contact("Ada", "Lovelace")
    )
  : new None();
```

  </template>
</CodeSplitter>

And it switches the same way:

<CodeSplitter>
  <template #left>

```python
match find_contact("Ada"):
    case Some(value=found):
        print(f"Hello, {found.first_name}")
    case Nothing():
        print("Who?")
```

  </template>
  <template #right>

```csharp
var message = FindContact("Ada") switch {
  Some<Contact> found =>
    $"Hello, {found.Value.FirstName}",
  None => "Who?",
  null => "Who?"
};
```

  </template>
</CodeSplitter>

This is the closest C# gets to the `Option` or `Result` types that folks reach for in Rust.  Read more about type parameters in [Generics](./generics.md).

::: tip Idiomatic Python: `T | None` *is* the option type
Don't build `Option[T]` in Python unless you have a reason.  `Contact | None` is understood by every tool in the ecosystem, and `ty` already makes you check for `None` before you touch the value.  Wrapper types like `Some`/`Nothing` earn their keep when `None` is itself a legitimate value (say, a cache that can store `None`) and you need to tell "missing" from "present but empty".
:::

If "nothing" needs to explain *why*, you want a `Result[T, E]` instead.  It's two generic cases and one alias:

```python{9}
@dataclass(frozen=True)
class Ok[T]:
    value: T

@dataclass(frozen=True)
class Err[E]:
    error: E

type Result[T, E] = Ok[T] | Err[E]

def parse_seats(raw: str) -> Result[int, str]:
    if raw.isdigit():
        return Ok(int(raw))
    return Err(f"not a number: {raw!r}")

match parse_seats("eight"):
    case Ok(value=seats):
        print("seats:", seats)
    case Err(error=message):
        print("error:", message)  # error: not a number: 'eight'
```

::: warning Exceptions are still the default
Python's culture is *exceptions first* (see [Error Handling](./error-handling.md)), and most libraries raise rather than return `Err`.  Use `Result` at seams you control, such as parsing and validation, where the failure is an expected outcome and not an exceptional one.
:::

### Under the Hood

Two details worth knowing before you put unions on a hot path in C#:

- The compiler turns `public union TransitOption(...)` into a struct marked with `[Union]` that implements `System.Runtime.CompilerServices.IUnion`.  It stores the active case in a single `object? Value`, which means **value-type cases get boxed**.
- If boxing shows up in a profile, you can write your own `[Union]` struct that exposes single-argument case constructors plus `Value`, `HasValue`, and typed `TryGetValue` members.  The compiler treats it like any other union.

Most of the time the generated version is fine.  I'd only hand-roll one after measuring.

Python has no such split: every instance is already a heap object, `A | B` in an annotation costs nothing at runtime, and `@dataclass(slots=True)` trims per-instance memory if you're allocating millions of cases.

## Closed Hierarchies (`closed`)

Sometimes the variants aren't unrelated at all.  A `CardPayment` and a `BankTransfer` both have an amount, and you'd like to write that field once.  That's an inheritance hierarchy, and what C# was missing is a way to say *"these are all the subclasses, and nobody else gets to add more."*

That's `closed`.  Python has no keyword for it, but the next best thing is a base class, `@final` leaves, and a union alias that lists every case for the type checker:

<CodeSplitter>
  <template #left>

```python{3,5,10,15}
@dataclass(frozen=True)
class Payment:
    amount: Decimal  # 👈 Declared once

@final
@dataclass(frozen=True)
class CardPayment(Payment):
    last4: str

@final
@dataclass(frozen=True)
class BankTransfer(Payment):
    iban: str

type AnyPayment = CardPayment | BankTransfer

def fee(p: AnyPayment) -> Decimal:
    match p:
        case CardPayment(amount=a):
            return a * Decimal("0.029")
        case BankTransfer():
            return Decimal("0.50")
        case _:
            assert_never(p)
```

  </template>
  <template #right>

```csharp{2,14-16}
// 👇 `closed` base: implicitly abstract
public closed record Payment(decimal Amount);

public sealed record CardPayment(
  decimal Amount,
  string Last4
) : Payment(Amount);

public sealed record BankTransfer(
  decimal Amount,
  string Iban
) : Payment(Amount);

decimal Fee(Payment payment) => payment switch {
  CardPayment c => c.Amount * 0.029m,
  BankTransfer => 0.50m
  // 👆 No `_` arm needed
};
```

  </template>
</CodeSplitter>

Same exhaustive match, but now `amount` is declared once on the base type and every case gets it.  Add a `Wallet` payment type later and `Fee` produces a `CS8509` warning until you handle it (in Python, add it to the `AnyPayment` alias and `ty` reports the same gap).

The same works with plain classes and shared behavior:

<CodeSplitter>
  <template #left>

```python{1,5-6,12,30-31}
class Vehicle(ABC):
    def __init__(self, seats: int) -> None:
        self.seats = seats

    @abstractmethod
    def wheels(self) -> int: ...

    def describe(self) -> str:
        name = type(self).__name__
        return f"{name} with {self.seats} seats"

@final
class Car(Vehicle):
    def wheels(self) -> int:
        return 4

@final
class Suv(Vehicle):
    def wheels(self) -> int:
        return 4

@final
class Minivan(Vehicle):
    def wheels(self) -> int:
        return 4

vehicle = Suv(7)
print(vehicle.describe())  # "Suv with 7 seats"

Vehicle(5)
# ❌ TypeError: can't instantiate abstract class
```

  </template>
  <template #right>

```csharp{1,8-9,19-21}
public closed class Vehicle(int seats) {
  public int Seats { get; } = seats;

  public string Describe() =>
    $"{GetType().Name} with {Seats} seats";
}

public sealed class Car(int seats)
  : Vehicle(seats);
public sealed class Suv(int seats)
  : Vehicle(seats);
public sealed class Minivan(int seats)
  : Vehicle(seats);

var vehicle = new Suv(7);
Console.WriteLine(vehicle.Describe());
// "Suv with 7 seats"

new Vehicle(5);
// ❌ CS0144: cannot create an instance
// of the abstract type 'Vehicle'
```

  </template>
</CodeSplitter>

The rules I keep in my head for C# `closed`:

- A `closed` base is **implicitly abstract**; you can't `new` it.  In Python you get the same effect by giving the base a single `@abstractmethod`, which is why `wheels()` shows up on the left.
- Direct subclasses must live in the **same assembly** (project) as the base.  Code in other projects can use the hierarchy but can't add to it.
- It works for classes and records only.  **`closed interface` is not allowed.**
- Mark the leaf classes `sealed` (`@final` in Python).  An open leaf can still be subclassed from another assembly, and that quietly reopens the hierarchy you just closed.

::: info A word on Python
Python can't close a hierarchy: anyone can write `class Wallet(Payment)` in another module, and `ty` has no way to know about it.  That's why the exhaustive `match` goes through the `AnyPayment` alias and not through `Payment`; the alias is your hand-maintained "closed list".  `@final` on the leaves stops further subclassing of the *cases*, which is the part `ty` can verify.
:::

::: tip Idiomatic Python: put the behavior on the classes
A `match` over a closed set of variants is great when the logic lives *outside* the data (parsing, rendering, serialization).  When the logic is really a property of each variant, just use polymorphism:

```python
class Charge(ABC):
    def __init__(self, amount: Decimal) -> None:
        self.amount = amount

    @abstractmethod
    def fee(self) -> Decimal: ...

class CardCharge(Charge):
    def fee(self) -> Decimal:
        return self.amount * Decimal("0.029")

class BankCharge(Charge):
    def fee(self) -> Decimal:
        return Decimal("0.50")
```

Adding a variant means writing one class, and the abstract method guarantees it can't forget `fee()`.  C# developers will recognize this as the classic virtual-method design that `closed` is *not* trying to replace.
:::

## Union or Closed?

|Question|`union`|`closed` hierarchy|Python analog|
|--|--|--|--|
|**Do the cases share a base type?**|No need; cases can be unrelated (even `string` and `int`)|Yes; one base class or record|`A \| B` alias (no base), or base plus alias|
|**Shared fields and behavior?**|Not really; each case stands alone|Yes; declare once on the base|Base class or dataclass inheritance|
|**Who can add a case?**|Only the person editing the `union` declaration|Only code in the declaring assembly|Whoever edits the alias (the base stays open)|
|**Exhaustive `switch`?**|Yes (`CS8509`)|Yes (`CS8509`)|`ty`, via `assert_never` (also raises at runtime)|
|**Can be `default`/null?**|Yes (struct); add a `null` arm|Normal reference rules (it's a class)|Only if you add `\| None`|
|**Allocation**|Boxes value-type cases unless you write a custom `[Union]`|Normal class allocation|Normal object allocation|
|**Validates JSON?**|Via `System.Text.Json`|Via `System.Text.Json`|Pydantic `Field(discriminator=...)`|

Rough rule: if you find yourself wanting a base class *just* so the types can go in the same variable, use a `union`.  If the base class already exists because the variants share real state, use `closed`.  In Python, start with the alias and only add a base class when you have real shared state.

::: warning Pre-C# 15 targets
If you're stuck on .NET 10 or earlier, [OneOf](https://github.com/mcintyre321/OneOf) and [dunet](https://github.com/domn1995/dunet) get you most of the way there for unions.  For hierarchies, the usual workaround is a private constructor on the base type with the subclasses nested inside it.
:::

## Run the Examples

Each snippet on this page has a runnable Python script (you need Python 3.15 and `uv`) and a C# file-based app (you need the .NET 11 SDK, see [Getting Started](../getting-started.md)):

|File|What it shows|
|--|--|
|[`tagged_union.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/unions_and_closed_hierarchies/tagged_union.py)|`TypedDict` tagged union, `assert_never` at runtime|
|[`transit_union.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/unions_and_closed_hierarchies/transit_union.py)|`TransitOption` alias, `isinstance`, exhaustive `match`, `None` arm|
|[`discriminated_models.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/unions_and_closed_hierarchies/discriminated_models.py)|Pydantic discriminated union validating JSON|
|[`option_result.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/unions_and_closed_hierarchies/option_result.py)|Generic `Option[T]` and `Result[T, E]`|
|[`closed_payment.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/unions_and_closed_hierarchies/closed_payment.py)|Shared `amount` base, `@final` leaves, polymorphic variant|
|[`closed_vehicle.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/basics/unions_and_closed_hierarchies/closed_vehicle.py)|Shared behavior with an abstract base|

```shell
uv run python src/python/scripts/basics/unions_and_closed_hierarchies/transit_union.py
```

The C# counterparts are [`transit-union.cs`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/csharp/fileapps/basics/unions-and-closed-hierarchies/transit-union.cs), [`generic-option-union.cs`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/csharp/fileapps/basics/unions-and-closed-hierarchies/generic-option-union.cs), [`closed-payment-hierarchy.cs`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/csharp/fileapps/basics/unions-and-closed-hierarchies/closed-payment-hierarchy.cs), and [`closed-vehicle-hierarchy.cs`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/csharp/fileapps/basics/unions-and-closed-hierarchies/closed-vehicle-hierarchy.cs):

```shell
dotnet run src/csharp/fileapps/basics/unions-and-closed-hierarchies/transit-union.cs
```

Official docs: [`union`](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/union), [`closed`](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/keywords/closed), and [what's new in C# 15](https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-15).
