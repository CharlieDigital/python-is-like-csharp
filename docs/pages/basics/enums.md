# Enums

Both Python and C# have a real `enum` type, and in both languages it is the right tool for a fixed set of named constants.  C# `enum`s are thin wrappers over integers that compile to efficient integer values.  Python `Enum`s are full classes: each member is a singleton *object* with a `name` and a `value`, and you can hang methods and properties off them.

Python's standard library gives you a family of enums to pick from:

|Python|Use it when...|C# analogue|
|--|--|--|
|`Enum`|Members are opaque; they should *not* compare equal to ints or strings|`enum` (but stricter)|
|`IntEnum`|Members must behave like ints (legacy APIs, protocol codes)|`enum Foo : int`|
|`StrEnum`|Members are strings on the wire (JSON, query params), 3.11+|`enum` + `JsonStringEnumConverter`|
|`Flag` / `IntFlag`|Members combine with `\|` as bit flags|`[Flags] enum`|

## Basics

<CodeSplitter>
  <template #left>

```python
from enum import Enum, IntEnum, auto


# Using default values
class Status(Enum):
    DEFAULT = auto()
    QUEUED = auto()
    PROCESSING = auto()
    COMPLETED = auto()
    SUCCESS = auto()
    ERROR = auto()


# Using explicit values
class Priority(IntEnum):
    DEFAULT = 5
    QUEUED = 10
    PROCESSING = 15
    COMPLETED = 20
    SUCCESS = 25
    ERROR = 30
```

  </template>
  <template #right>

```csharp
// Using default values
enum Status {
  Default,
  Queued,
  Processing,
  Completed,
  Success,
  Error
}

// Using explicit values
enum Priority {
  Default = 5,
  Queued = 10,
  Processing = 15,
  Completed = 20,
  Success = 25,
  Error = 30
}
```

  </template>
</CodeSplitter>

Note that `auto()` starts at **1**, while C# starts at **0**.  Python `Enum` members are not integers unless you ask for it:

```python
Status.QUEUED == 2  # False (plain Enum)
Priority.QUEUED == 10  # True (IntEnum)
Status.QUEUED.name  # "QUEUED"
Status.QUEUED.value  # 2
list(Priority)  # Every member, in definition order
```

::: tip Idiomatic Python: members are `UPPER_SNAKE_CASE`
C# members are `PascalCase`; Python members are `UPPER_SNAKE_CASE` because they are constants.  Type them that way from the start; every Python reader expects it.
:::

::: warning Python validates, C# casts
`Priority(99)` raises `ValueError: 99 is not a valid Priority`.  In C#, `(Priority)99` succeeds and gives you a value that is not a member of the enum.  Use `Enum.IsDefined` (or a `switch` with a default) if you need the Python behavior.
:::

## Use as Flags

In C# [enums can be used as *flags* as well](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/enum#enumeration-types-as-bit-flags).  Python has `IntFlag` (and `Flag` for opaque members).

<CodeSplitter>
  <template #left>

```python{4,15}
from enum import IntFlag


class Status(IntFlag):
    DEFAULT = 0
    QUEUED = 1
    PROCESSING = 2
    COMPLETED = 4
    SUCCESS = 8
    ERROR = 16


done = Status.COMPLETED | Status.SUCCESS

if Status.SUCCESS in done:
    print("Completed successfully")

failed = Status.COMPLETED | Status.ERROR

if Status.ERROR in failed:
    print("Completed with error")
```

  </template>
  <template #right>

```csharp{1,13}
[Flags]
enum Status {
  Default = 0,
  Queued = 1,
  Processing = 2,
  Completed = 4,
  Success = 8,
  Error = 16
}

var done = Status.Completed | Status.Success;

if (done.HasFlag(Status.Success)) {
  Console.WriteLine("Completed successfully");
}

var failed = Status.Completed | Status.Error;

if ((failed & Status.Error) == Status.Error) {
  Console.WriteLine("Completed with error");
}
```

  </template>
</CodeSplitter>

Bit flags like this are an efficient way to store values like permissions and statuses while still being easy to use and accessible because of the `enum` type.  `repr(done)` in Python shows `<Status.COMPLETED|SUCCESS: 12>`, which is much nicer than the raw `12`.

## Serialization

For serialization, Python wins by default.  Pydantic writes the enum's `value`, so a `StrEnum` serializes as a string and an `IntEnum` as a number, and it validates on the way back in.  In C#, the default is the number, and you opt in to strings with `JsonStringEnumConverter`.

<CodeSplitter>
  <template #left>

```python
from enum import IntEnum, StrEnum
from pydantic import BaseModel


class Status(IntEnum):
    QUEUED = 1
    COMPLETED = 4


class Stage(StrEnum):
    QUEUED = "queued"
    COMPLETED = "completed"


class Job(BaseModel):
    name: str
    status: Status
    stage: Stage


job1 = Job(
    name="job1",
    status=Status.COMPLETED,
    stage=Stage.COMPLETED,
)

print(job1.model_dump_json())
# {"name":"job1","status":4,
#  "stage":"completed"}
```

  </template>
  <template #right>

```csharp
#:property PublishAot=false
using System.Text.Json;
using System.Text.Json.Serialization;

var options = new JsonSerializerOptions {
  Converters = { new JsonStringEnumConverter() }
};

var job1 = new Job("job1", Status.Completed);

Console.WriteLine(JsonSerializer.Serialize(job1));
// {"Name":"job1","Status":4}

Console.WriteLine(
  JsonSerializer.Serialize(job1, options)
);
// {"Name":"job1","Status":"Completed"}

enum Status { Default = 0, Completed = 4 }

record Job(string Name, Status Status);
```

  </template>
</CodeSplitter>

Serialization can also be [customized using attributes](https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/customize-properties#custom-enum-member-names) in C#.

::: tip Idiomatic Python: `Literal` for small, closed sets
For a handful of string options on an API model, a `Literal` is often lighter than an enum and Pydantic validates it just as strictly:

```python
type Mode = Literal["fast", "safe"]

class Run(BaseModel):
    mode: Mode  # "slow" fails validation
```

Reach for `StrEnum` when you want to iterate over the members, attach methods, or reference them by name (`Stage.QUEUED`) across the codebase.  FastAPI and Litestar both turn either into an OpenAPI `enum`.
:::
