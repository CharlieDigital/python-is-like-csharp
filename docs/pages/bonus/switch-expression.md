# Switch Expressions

C# **switch expressions** (introduced in C# 8.0) provide a concise and readable way to handle multiple conditions compared to traditional `switch-case` statements.  Unlike the classic `switch`, where each case block ends with a `break`, the switch expression *evaluates to a value* and can be used directly in assignments and return statements.  That makes it ideal for mapping a value to another value, or for running simple logic, in a compact format.

One of the key advantages of switch expressions is **exhaustiveness checking**.  The compiler can verify that all possible cases are handled, and it flags a missing case, which is especially helpful with enums and unions where every possible value must be accounted for.  Switch expressions also support pattern matching (property, relational, tuple, and type patterns), for more flexible condition checking on complex data.

Python has had structural pattern matching since 3.10 (`match` / `case`), and it's every bit as capable as C#'s patterns.  The big difference is the grammar: **a Python `match` is a statement, not an expression**.

::: warning `match` doesn't produce a value
In C#, `var seats = vehicle switch { ... };` is one expression.  In Python, `seats = match vehicle: ...` is a syntax error.  A `match` block is a statement: each `case` runs *statements* (an assignment, a `return`, a `raise`), and you can't drop it into a lambda, an f-string, a default argument, or the right-hand side of `=`.

The usual workarounds:

- **Put the `match` in a small function** and `return` from each `case` (this is what the examples on this page do).
- **Assign inside each `case`** (works, but the type checker has to prove the variable is always set).
- **Use a `dict` lookup** when you're just mapping one value to another.
- **Use a conditional expression** (`a if cond else b`) for two-way choices.
:::

## Exhaustive Checks

One of the best features of switch expressions in C# is exhaustive type checking.  Python gets there with `match` plus [`typing.assert_never`](https://docs.python.org/3/library/typing.html#typing.assert_never): if you add an option and forget a `case`, `ty` flags the `assert_never` call because the leftover type is no longer `Never`.

<CodeSplitter>
  <template #left>

```python
from typing import Literal, assert_never, final

type VehicleOption = Literal[
    "car", "suv", "minivan"
]

@final
class Car: ...
@final
class Suv: ...
@final
class Minivan: ...

# 👇 The "closed" set: only these three
type Vehicle = Car | Suv | Minivan

# `match` is a statement: wrap it in a function
def create(option: VehicleOption) -> Vehicle:
    match option:
        case "car":
            return Car()
        case "suv":
            return Suv()
        case "minivan":
            return Minivan()
        case _ as unreachable:
            # ty reports a missing case here
            assert_never(unreachable)

vehicle = create("suv")  # Suv
```

  </template>
  <template #right>

```csharp
enum VehicleOption { Car, Suv, Minivan }

abstract class Vehicle { }
class Car : Vehicle { }
class Suv : Vehicle { }
class Minivan : Vehicle { }

var request = new {
  Vehicle = VehicleOption.Suv,
  PassengerCount = 5
};

// Exhaustiveness is a warning (default) or an
// error (configure in .csproj)
Vehicle vehicle = request.Vehicle switch {
  VehicleOption.Car => new Car(),
  VehicleOption.Suv => new Suv(),
  VehicleOption.Minivan => new Minivan(),
  _ => throw new ArgumentException("Invalid")
};
```

  </template>
</CodeSplitter>


C# can also match on the whole object with a property pattern:

<CodeSplitter>
  <template #left>

```python
match request:
    case Request(vehicle="car"):
        vehicle = Car()
    case Request(vehicle="suv"):
        vehicle = Suv()
    case Request(vehicle="minivan"):
        vehicle = Minivan()
    case _:
        raise ValueError("Invalid")
```

  </template>
  <template #right>

```csharp
Vehicle vehicle = request switch {
  { Vehicle: VehicleOption.Car } => new Car(),
  { Vehicle: VehicleOption.Suv } => new Suv(),
  { Vehicle: VehicleOption.Minivan } =>
    new Minivan(),
  _ => throw new ArgumentException("Invalid")
};
```

  </template>
</CodeSplitter>

Both languages read the property and compare it.

::: tip Idiomatic Python: a `dict` for value-to-value maps
When all you do is turn one value into another (no logic in the arms), a lookup table is shorter than a `match`, and it *is* an expression.  This is the Python version of the `Record` trick you'd use in TypeScript:

```python
vehicles: dict[VehicleOption, type[Vehicle]] = {
    "car": Car,
    "suv": Suv,
    "minivan": Minivan,
}

vehicle = vehicles["suv"]()
```

A `Literal` key type lets `ty` check each key, but a dict does not guarantee that every key is present.  Use `match` when the arms differ in shape or carry logic.
:::

## Pattern Matching

[Tim Deschryver](https://timdeschryver.dev/blog/pattern-matching-examples-in-csharp) has the best overview of the extensive pattern matching capabilities that can be used with switch expressions in C#.  For Python, the [PEP 636 tutorial](https://peps.python.org/pep-0636/) is the friendliest starting point.

Switching on types, for example, is just one of the many really useful features of pattern matching in both languages.

<CodeSplitter>
  <template #left>

```python
# Continue from our example above
def label(vehicle: Vehicle) -> str:
    match vehicle:
        case Car():
            return "Your car is arriving soon"
        case Suv():
            return "Your SUV is arriving soon"
        case Minivan():
            return "Your minivan is arriving soon"
        case _ as unreachable:
            assert_never(unreachable)

# Tuple pattern; `if` guards add the tests
def pick(pax: int, bags: int) -> Vehicle:
    match (pax, bags):
        case (p, b) if p > 6 and b > 8:
            return Minivan()
        case (p, b) if p > 4 and b > 4:
            return Suv()
        case _:
            return Car()

label(vehicle)  # "Your SUV is arriving soon"
pick(5, 6)  # Suv
```

  </template>
  <template #right>

```csharp
// Continue from our example above
var label = vehicle switch {
  Car => "Your car is arriving soon",
  Suv => "Your SUV is arriving soon",
  Minivan => "Your minivan is arriving soon",
  _ => "We cannot find your vehicle"
}; // "Your SUV is arriving soon"

// Numeric patterns matching on a Tuple
Vehicle vehicle3 =
  (Passengers: 5, Luggage: 6) switch {
    (> 6, > 8) => new Minivan(),
    (> 4, > 4) => new Suv(),
    _ => new Car()
  }; // Suv
```

  </template>
</CodeSplitter>

Notice the two different fallbacks.  The `_` arm stays on the `enum` switch earlier because a C# enum can hold any number (`(VehicleOption)42` is legal).  The type switch also needs a fallback because `Vehicle` is an open hierarchy.  Read more about [closed hierarchies and unions](../basics/unions-and-closed-hierarchies.md).

Python lands in the same place by a different road.  A `Literal` or a union of `@final` classes is closed *for the type checker*, so the last `case` is `assert_never`, not a default.  That arm still exists at runtime (nothing stops a caller from passing `"truck"` to untyped code), so it raises instead of silently returning something.  At a real input boundary, validate with Pydantic first.

C# has relational patterns (`> 6`) built in, while Python uses a guard (`if p > 6`) after the pattern.  Python's patterns can go places C# patterns can't: `case {"kind": "card", "last_four": digits}` destructures a `dict` (a decoded JSON payload, say), and `case [first, *rest]` destructures a sequence.

::: tip Idiomatic Python: match on the class, not on its name
The TypeScript version of this example switches on `vehicle.constructor.name`.  Don't port that to Python as `type(vehicle).__name__ == "Suv"`.  It breaks with subclasses and renames, and the type checker can't narrow anything.  A class pattern (`case Suv():`) does an `isinstance` check *and* narrows the type inside the arm.
:::

## Run the Examples

|Topic|Python|C#|
|--|--|--|
|Exhaustive checks, type patterns, tuple patterns|[`vehicle_match.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/bonus/switch_expression/vehicle_match.py)|[`vehicle-switch-expressions.cs`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/csharp/fileapps/bonus/switch-expression/vehicle-switch-expressions.cs)|

```shell
uv run python src/python/scripts/bonus/switch_expression/vehicle_match.py
dotnet run src/csharp/fileapps/bonus/switch-expression/vehicle-switch-expressions.cs
```
