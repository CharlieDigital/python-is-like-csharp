# JSON Serialization

In both Python and C#, **JSON serialization** is how you turn objects into JSON strings for storage, transmission, or APIs.  Both ecosystems have built-in tooling, but the defaults are very different.

In Python, the standard library's `json` module gives you `json.dumps()` and `json.loads()`.  It's simple and works for dictionaries, lists, strings, and numbers.  Hand it a class instance, a `datetime`, or an `Enum` and it raises a `TypeError`.  Hand `loads()` a payload and you get back a plain `dict`: no types, no validation, and no complaints until you read a key that isn't there.

C# ships `System.Text.Json` (built-in since .NET Core 3.0).  It serializes and deserializes straight to and from typed objects, with converters for the cases that need more control.  Python gets the same ergonomics from **Pydantic v2** -- which is why nearly every FastAPI, Litestar, and typed-Python backend already depends on it.  Pydantic's core is written in Rust, so it is also fast.

::: tip Idiomatic Python: don't hand-roll `json.dumps(obj.__dict__)`
It's tempting to port the C# habit of "just serialize the object" by calling `json.dumps(obj.__dict__)` or `json.dumps(asdict(obj))`.  Both fall over on nested types, enums, and dates.  Use `BaseModel.model_dump_json()` for models, or `TypeAdapter(SomeType).dump_json(value)` for dataclasses, `TypedDict`s, and unions (see [Unions](#unions) below).
:::

## Basics

<CodeSplitter>
  <template #left>

```python{14,19}
from pydantic import BaseModel

class Vehicle(BaseModel):
    max_seats: int

class Car(Vehicle):
    max_seats: int = 4

class Suv(Vehicle):
    max_seats: int = 6
    has_3rd_row: bool = True

suv = Suv()
json = suv.model_dump_json()

print(json)
# {"max_seats":6,"has_3rd_row":true}

car = Car.model_validate_json(json)

print(car)  # max_seats=6
```

  </template>
  <template #right>

```csharp{18,23}
using System.Text.Json;
using System.Text.Json.Serialization;

abstract record Vehicle {
  public abstract int MaxSeats { get; init; }
}

record Car : Vehicle {
  public override int MaxSeats { get; init; } = 4;
}

record Suv : Vehicle {
  public override int MaxSeats { get; init; } = 6;
  public bool Has3rdRow => true;
}

var suv = new Suv();
var json = JsonSerializer.Serialize(suv);

Console.WriteLine(json);
// {"MaxSeats":6,"Has3rdRow":true}

var car = JsonSerializer.Deserialize<Car>(json);

Console.WriteLine(car); // Car { MaxSeats = 6 }
```

  </template>
</CodeSplitter>

Pydantic's `model_dump_json()` returns a `str` (it never leaves you holding a `dict` by accident) and `model_validate_json()` parses *and* validates in a single pass.  Don't call `json.loads()` and then `Model(**data)`; you pay for two parses and lose some of the error detail.

The Python and C# versions behave alike here: the deserializer is happy to accept the SUV as a `Car`.  It silently drops the field that doesn't belong.  [This script](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/advanced/json_serialization/polymorphic_defaults.py) runs the Python side.

::: tip Running the C# as file-based apps?
In .NET 11, [file-based apps](https://learn.microsoft.com/en-us/dotnet/core/sdk/file-based-apps) default to `PublishAot=true`, and that turns off reflection-based `System.Text.Json`.  You'll get an `InvalidOperationException: Reflection-based serialization has been disabled` on the first `JsonSerializer.Serialize(...)`.

Add `#:property PublishAot=false` at the top of the file, or use a source-generated `JsonSerializerContext` (see [Unions](#unions) below).  A regular `.csproj` project isn't affected.
:::

## Constraining Serialization

By default, Pydantic *ignores* unknown fields (`extra="ignore"`), just like `System.Text.Json` ignores unmapped members.  That's friendly for evolving APIs, and risky when you persist the result.

In Pydantic, you tighten it with `ConfigDict(extra="forbid")`.  Setting it on the base class applies it to every subclass:

```python{4,15}
from pydantic import BaseModel, ConfigDict, ValidationError

class Vehicle(BaseModel):
    model_config = ConfigDict(extra="forbid")  # 👈
    max_seats: int

class Car(Vehicle):
    max_seats: int = 4

class Suv(Vehicle):
    max_seats: int = 6
    has_3rd_row: bool = True

try:
    Car.model_validate_json(Suv().model_dump_json())
except ValidationError as ex:
    print(ex.errors()[0]["type"], ex.errors()[0]["loc"])
    # extra_forbidden ('has_3rd_row',)
```

In C#, we fix the same issue with an annotation:

```csharp{1,6}
[JsonUnmappedMemberHandling(JsonUnmappedMemberHandling.Disallow)]
record Car : Vehicle {
  public override int MaxSeats { get; init; } = 4;
}

[JsonUnmappedMemberHandling(JsonUnmappedMemberHandling.Disallow)]
record Suv : Vehicle {
  public override int MaxSeats { get; init; } = 6;
  public bool Has3rdRow => true;
}

// Error: System.Text.Json.JsonException: The JSON property 'Has3rdRow'
// could not be mapped to any .NET member contained in type 'Car'.
```

::: tip Manage this behavior globally
The [`JsonSerializerOptions` class](https://learn.microsoft.com/en-us/dotnet/api/system.text.json.jsonserializeroptions?view=net-11.0#properties) allows managing this more globally to prevent having to apply the `JsonUnmappedMemberHandling` on every class.  Set the [`UnmappedMemberHandling`](https://learn.microsoft.com/en-us/dotnet/api/system.text.json.jsonserializeroptions.unmappedmemberhandling?view=net-11.0#system-text-json-jsonserializeroptions-unmappedmemberhandling) to `JsonUnmappedMemberHandling.Disallow`.

The Pydantic equivalent is a shared base class with `model_config = ConfigDict(extra="forbid")`, which every model in your project inherits from.
:::

This type of behavior can prevent issues when persisting to document-oriented databases, for example, by ensuring that mismatches between the JSON structure and the class raise exceptions.  The runnable version is [`forbid_extra_fields.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/advanced/json_serialization/forbid_extra_fields.py).

::: tip Use validation at the boundary
Both languages already stop some data quality issues cold.  C# won't assign a `string` to an `int` property, and Pydantic won't either (it raises a `ValidationError`, and in `strict=True` mode it won't even coerce `"5"` into `5`).  Layer on `Field(ge=0, le=50)` in Pydantic or [data annotations](https://learn.microsoft.com/en-us/dotnet/api/system.componentmodel.dataannotations) in C# to handle the rest of the validation at the boundary.
:::

## Customizing Serialization

In both ecosystems you can tweak serialization with global options as well as per-field attributes.

We'll use this baseline model:

<CodeSplitter>
  <template #left>

```python
from enum import StrEnum
from pydantic import BaseModel

class VehicleType(StrEnum):
    CAR = "car"
    SUV = "suv"
    MINIVAN = "minivan"

class Driver(BaseModel):
    name: str
    vehicle_type: VehicleType
```

  </template>
  <template #right>

```csharp
using System.Text.Json;
using System.Text.Json.Serialization;

public enum VehicleType { Car, Suv, Minivan }

public record Driver(
  string Name,
  VehicleType VehicleType
);
```

  </template>
</CodeSplitter>

### Write Enum Labels and Camel Case Properties

By default, C# enums are written as their numeric value.  To transmit the label and make sure our properties are `camelCase` instead of `PascalCase`, we set the options.

Python flips it around: a `StrEnum` already writes its value (`"suv"`), and the properties come out as `snake_case`.  If your JSON consumers (a TypeScript frontend, say) want `camelCase`, set an **alias generator**:

<CodeSplitter>
  <template #left>

```python{5-8,21}
from pydantic import ConfigDict
from pydantic.alias_generators import to_camel

class Driver(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    name: str
    vehicle_type: VehicleType

driver = Driver(
    name="Ada", vehicle_type=VehicleType.SUV
)

print(driver.model_dump_json())
# {"name":"Ada","vehicle_type":"suv"}

# ⭐️ Write the aliases (camelCase)
print(driver.model_dump_json(by_alias=True))
# {"name":"Ada","vehicleType":"suv"}
```

  </template>
  <template #right>

```csharp{8-14,16}
var driver = new Driver("Ada", VehicleType.Suv);
var json = JsonSerializer.Serialize(driver);

Console.WriteLine(json);
// {"Name":"Ada","VehicleType":1}

// ⭐️ Write the enum label as well as lower case
var options = new JsonSerializerOptions {
  Converters = {
    new JsonStringEnumConverter()
  },
  PropertyNamingPolicy =
    JsonNamingPolicy.CamelCase,
};

json = JsonSerializer.Serialize(driver, options);

Console.WriteLine(json);
// {"name":"Ada","vehicleType":"Suv"}
```

  </template>
</CodeSplitter>

`populate_by_name=True` lets you construct the model with either spelling (`vehicle_type=` in Python code, `vehicleType` from incoming JSON).

::: tip Set it once on a base class
Writing `by_alias=True` at every call site is easy to forget.  Since Pydantic 2.11 you can put [`serialize_by_alias=True`](https://docs.pydantic.dev/latest/api/config/#pydantic.config.ConfigDict.serialize_by_alias) in the config of a shared `CamelModel` base class and every model that inherits from it writes `camelCase` by default.  This is the closest match to a global `JsonSerializerOptions`.  (FastAPI also serializes response models by alias by default.)
:::

### Alias Property Names

<CodeSplitter>
  <template #left>

```python{4-7}
from pydantic import Field

class NamedDriver(BaseModel):
    name: str = Field(alias="driverName")
    vehicle_type: VehicleType = Field(
        alias="vehicleClass"
    )

named = NamedDriver(
    driverName="Alan", vehicleClass="car"
)

print(named.model_dump_json(by_alias=True))
# {"driverName":"Alan","vehicleClass":"car"}
```

  </template>
  <template #right>

```csharp{3,5}
// ⭐️ We can also change the property name
public record NamedDriver(
  [property: JsonPropertyName("driverName")]
  string Name,
  [property: JsonPropertyName("vehicleClass")]
  VehicleType VehicleType
);

var namedDriver = new NamedDriver(
  "Alan", VehicleType.Car
);
json = JsonSerializer.Serialize(
  namedDriver, options
);

Console.WriteLine(json);
// {"driverName":"Alan","vehicleClass":"Car"}
```

  </template>
</CodeSplitter>

Note the `[property: ...]` target on the positional C# `record`.  Without `property:` the attribute lands on the constructor parameter instead of the generated property.  Python doesn't have this problem, since `Field(...)` is just a default value on a regular class attribute.

The runnable versions: [`custom_serialization_options.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/advanced/json_serialization/custom_serialization_options.py).

## Ignoring Fields

This is a very important tool to get "free" DTO types by getting the configuration of field and property include/excludes right at serialization.  Without it, you end up defining a client schema and a server schema that represent the same object, with a few fields stripped out for the client.

<CodeSplitter>
  <template #left>

```python{6}
from pydantic import BaseModel, Field

class LicensedDriver(BaseModel):
    name: str
    # 👇 Erased from JSON
    license_number: str = Field(exclude=True)
    vehicle_type: VehicleType

licensed = LicensedDriver(
    name="Charles",
    license_number="12345",
    vehicle_type=VehicleType.MINIVAN,
)

print(licensed.model_dump_json())
# {"name":"Charles","vehicle_type":"minivan"}
```

  </template>
  <template #right>

```csharp{8,9}
using System.Text.Json;
using System.Text.Json.Serialization;

public enum VehicleType { Car, Suv, Minivan }

public record LicensedDriver(
  string Name,
  [property: JsonIgnore] // 👈 Erased from JSON
  string LicenseNumber,
  VehicleType VehicleType
);

var licensedDriver = new LicensedDriver(
  "Charles",
  "12345",
  VehicleType.Minivan
);

json = JsonSerializer.Serialize(
  licensedDriver, options
);

Console.WriteLine(json);
// {"name":"Charles","vehicleType":"Minivan"}
```

  </template>
</CodeSplitter>

With both, you declare the exclusion *once* on the field and you can't forget to do it at a call site.  The alternative is a manual `model_dump(exclude={"license_number"})` at every place that serializes the model, or hand-writing a second "public" class.

::: tip Idiomatic Python: one model per boundary, not one model for everything
`Field(exclude=True)` removes the field from *every* dump, including `model_dump()` (not only the JSON).  When the "internal" and "public" shapes really differ, the idiomatic FastAPI approach is two models (`DriverInternal` and `DriverPublic`) and a `response_model=DriverPublic` on the route.  That also gets the public shape (and only that shape) into your [OpenAPI document](../how-to/openapi-bindings.md).

For secrets and sensitive values, also look at `pydantic.SecretStr` and `Field(repr=False)` so the value doesn't leak through logs and tracebacks.
:::

::: tip
We'll see in [Databases and ORMs](../intermediate/databases-and-orms.md) why declarative JSON field erasure is very useful.
:::

## Unions

C# 15 [unions](../basics/unions-and-closed-hierarchies.md) have no `kind` tag, so `System.Text.Json` in .NET 11 [writes the active case directly](https://learn.microsoft.com/en-us/dotnet/core/whats-new/dotnet-11/libraries#union-serialization).  Reading it back is the tricky part: how does the deserializer know which case it's looking at?

Here, `JsonUnionTypeStructuralClassifier` looks at the shape of the JSON and picks the case whose properties match.  That works when each case has distinct properties (it won't be able to tell a `Car` from a `Suv` that adds one field).

Pydantic does the same by default.  A plain `A | B | C` annotation in "smart mode" tries each member against the input and picks the best match.  Because a union isn't a model, you wrap it in a `TypeAdapter`:

<CodeSplitter>
  <template #left>

```python{7,19,25,28}
from typing import Literal
from pydantic import (
    BaseModel, ConfigDict, TypeAdapter
)

class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")

class Scooter(Strict):
    electric: bool

class Car(Strict):
    seats: int

class Train(Strict):
    type: Literal["bullet", "normal"]

# 👇 Pydantic tries each member in turn
type TransitOption = Scooter | Car | Train

adapter = TypeAdapter[TransitOption](
    TransitOption
)

transit = adapter.validate_json('{"seats":8}')
print(transit)  # seats=8

json = adapter.dump_json(transit)
print(json.decode())  # {"seats":8}
```

  </template>
  <template #right>

```csharp{27-29,32-34}
using System.Text.Json;
using System.Text.Json.Serialization;

TransitOption transit = new Car(8);

var json = JsonSerializer.Serialize(
  transit,
  TransitContext.Default.TransitOption
);
Console.WriteLine(json); // {"Seats":8}

var back = JsonSerializer.Deserialize(
  json,
  TransitContext.Default.TransitOption
);
Console.WriteLine(back is Car { Seats: 8 });

[JsonConverter(
  typeof(JsonStringEnumConverter<TrainType>))]
enum TrainType { Bullet, Normal }

record Scooter(bool Electric);
record Car(int Seats);
record Train(TrainType Type);

// 👇 Classify by the shape of the JSON
[JsonUnion(TypeClassifier =
  typeof(JsonUnionTypeStructuralClassifier))]
union TransitOption(Scooter, Car, Train);

// 👇 Source generator fills in the rest
[JsonSerializable(typeof(TransitOption))]
partial class TransitContext
  : JsonSerializerContext;
```

  </template>
</CodeSplitter>

::: warning Preview
C# 15 [unions](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/union) and the `System.Text.Json` union support in .NET 11 are preview features.  Syntax and behavior can change before release.
:::

Notice `extra="forbid"` on the Python side.  Our three cases happen to have distinct required fields, so it isn't strictly needed here.  But as soon as two members overlap or share optional fields, ignoring extras lets several members match and Pydantic has to pick one.  Forbidding extras is the Pydantic equivalent of "the shape must match exactly", and it has the same limit as the C# structural classifier: if the shapes can't be told apart, add a tag (see [Discriminated Unions](#discriminated-unions)).

The `partial class` on the C# side is the source-generated `JsonSerializerContext` pattern, which is also why this example runs as a file-based app without turning off AOT.  Read more about [how partial classes and source generators fit together](../bonus/partial-classes.md#source-generation).  Python has no such step: Pydantic builds its validator and serializer (in Rust) when the class or `TypeAdapter` is created, so there is nothing to generate and no reflection at serialization time.

### Discriminated Unions

When the payload has a tag, don't make the deserializer guess.  Tell it where to look.  Pydantic calls this a **discriminated union** (`Field(discriminator="kind")`).  In `System.Text.Json` it's `[JsonPolymorphic]` plus one `[JsonDerivedType]` per case, and it works in every supported .NET version, no C# 15 required.

<CodeSplitter>
  <template #left>

```python{12-15}
from typing import Annotated, Literal
from pydantic import BaseModel, Field, TypeAdapter

class Card(BaseModel):
    kind: Literal["card"]
    last_four: str

class Bank(BaseModel):
    kind: Literal["bank"]
    account: str

# 👇 Look at `kind`, then validate that member
Payment = Annotated[
    Card | Bank, Field(discriminator="kind")
]

adapter = TypeAdapter(Payment)
payment = adapter.validate_json(
    '{"kind":"bank","account":"ACME-1"}'
)

print(payment)  # kind='bank' account='ACME-1'

# {"kind":"crypto"} raises union_tag_invalid
```

  </template>
  <template #right>

```csharp{1-4}
[JsonPolymorphic(
  TypeDiscriminatorPropertyName = "kind")]
[JsonDerivedType(typeof(Card), "card")]
[JsonDerivedType(typeof(Bank), "bank")]
abstract record Payment;

record Card(string LastFour) : Payment;
record Bank(string Account) : Payment;

var json = JsonSerializer.Serialize<Payment>(
  new Bank("ACME-1")
);
Console.WriteLine(json);
// {"kind":"bank","Account":"ACME-1"}

var payment = JsonSerializer
  .Deserialize<Payment>(json);

Console.WriteLine(payment);
// Bank { Account = ACME-1 }
```

  </template>
</CodeSplitter>

Discriminated unions are also faster to validate (Pydantic jumps straight to the right member) and produce far better error messages: you get `union_tag_invalid` and the list of valid tags, not one error per member of the union.  They also show up properly in your OpenAPI spec (as `oneOf` with a `discriminator`), so generated clients get a real tagged union.  See [Unions and Closed Hierarchies](../basics/unions-and-closed-hierarchies.md).

::: info By default, the C# discriminator must come first
`System.Text.Json` expects the `"kind"` property to be the first property in the JSON object unless you opt into out-of-order metadata.  Pydantic doesn't care where `kind` sits.  See the [polymorphism docs](https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/polymorphism).
:::

The runnable Python version of both union styles is [`unions.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/advanced/json_serialization/unions.py).

## Comparing the Approaches

|Approach|Runs When|Reflection at Runtime?|Good For|
|--|--|--|--|
|**Pydantic `BaseModel`**|Model class creation|No (validator and serializer are built once, in Rust)|API models, settings, anything crossing a boundary|
|**Pydantic `TypeAdapter`**|Adapter creation|No|Unions, `TypedDict`s, dataclasses, `list[Model]`|
|**`System.Text.Json` (reflection)**|First use of a type|Yes|Quick scripts, internal tools|
|**`System.Text.Json` (`JsonSerializerContext`)**|Build time (Roslyn)|No|Native AOT, startup-sensitive services|

::: tip Build the `TypeAdapter` once
Creating a `TypeAdapter` builds the validator, which isn't free.  Create it once at module level (like a `static readonly JsonSerializerOptions` in C#) instead of inside a request handler.
:::

## More Reading

- [Pydantic JSON docs](https://docs.pydantic.dev/latest/concepts/json/) and [unions](https://docs.pydantic.dev/latest/concepts/unions/)
- [Pydantic `TypeAdapter`](https://docs.pydantic.dev/latest/concepts/type_adapter/)
- [Pydantic alias generators](https://docs.pydantic.dev/latest/concepts/alias/)
- [`System.Text.Json` overview](https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/overview)
- [`System.Text.Json` source generation](https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/source-generation)
