# Null Handling

Python represents the absence of a value with `None`, and there is no way to declare a variable without assigning something to it.  `None` is a singleton, so you test it with `is None` (not `== None`).  At runtime, any name can hold `None`.  With a type checker like `ty`, a name can only hold `None` if its annotation says so (`str | None`).

C# uses `null`, and every variable must be assigned before use.  Value types (e.g., `int`, `bool`) cannot be `null` unless explicitly made nullable using `?` (e.g., `int? x = null;`, which is a distinct `Nullable<int>` type).  Reference types (e.g., `string`, `object`) can be `null` by default, but with nullable reference types enabled (`string? name = null;`) the compiler warns on unintended `null` dereferences.

The two systems line up nicely.  Python's `str | None` plays the role of C#'s `string?`, and `ty` plays the role of the nullable flow analysis.  The big difference is that C# ships this in the compiler and Python needs you to run the checker.

::: info What happens when you get it wrong
At runtime, a missed `None` check in Python raises `AttributeError: 'NoneType' object has no attribute 'split'`.  C# raises `NullReferenceException`.  Same bug, different name.
:::

## Nullability

<CodeSplitter>
  <template #left>

```python
x: str | None = None


def find_user(
    name: str, email: str | None
) -> list[User]:
    if email is None or not email.strip():
        # Handle null or blank email
        return []
    return lookup(name, email)


# No ?. operator: spell the check out
handle = email.split("@")[0] if email else None

# No ! operator: assert to narrow the type
assert email is not None
handle = email.split("@")[0]
```

  </template>
  <template #right>

```csharp
string? x = null;

User[] FindUser(string name, string? email) {
  if (string.IsNullOrWhiteSpace(email)) {
    // Handle null or blank email
    return [];
  }
  return Lookup(name, email);
}

// Null-conditional operator
var handle = email?.Split("@")[0];

// Null-forgiving operator
var handle2 = email!.Split("@")[0];
```

  </template>
</CodeSplitter>

::: warning Python has no `?.`
[PEP 505](https://peps.python.org/pep-0505/) proposed `?.` and `??` and has been deferred for years.  Do not look for them; they are not in Python 3.15 either.  The idiom is an explicit `is None` check, a conditional expression, or `getattr(obj, "name", None)`.
:::

::: tip Idiomatic Python: narrow with `is None`, not truthiness
`if not email:` is true for `None` *and* `""`.  That is sometimes what you want and often a bug.  Say `is None` when you mean `None`.  `ty` narrows `str | None` to `str` after `if email is not None:`, just like C# flow analysis.
:::

## Null Coalescing

<CodeSplitter>
  <template #left>

```python
handle = (
    email.split("@")[0] if email else user_id
)

# No ??= operator; these are the same
if handle is None:
    handle = "unknown"
```

  </template>
  <template #right>

```csharp
var handle = email?.Split("@")[0] ?? userId;

handle ??= "unknown";
// 👆👇These are equivalent
if (handle == null) {
  handle = "unknown";
}
```

  </template>
</CodeSplitter>

The closest thing to `??` in Python is `or`, and it is a trap.  `or` replaces *every falsy value*, including `0` and `""`:

<CodeSplitter>
  <template #left>

```python
retries: int | None = 0

print(retries or 3)  # 3 (surprise!)

# What you meant
print(3 if retries is None else retries)
# 0
```

  </template>
  <template #right>

```csharp
int? retries = 0;

Console.WriteLine(retries ?? 3);
// 0

// `??` only looks at null
```

  </template>
</CodeSplitter>

::: tip Idiomatic Python: `dict.get` is your `?.` and `??` for dictionaries
`ages.get("Zed")` returns `None` for a missing key, and `ages.get("Zed", 0)` returns a default.  That is the Python spelling of C#'s `TryGetValue`.  See [Collections](./collections.md#dictionaries).
:::

## Pattern Matching with `None`

In C#, you can use *[pattern matching](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/operators/patterns)* with `null` values.  Python 3.10+ has structural pattern matching with `match`, which reads similar even though it is more limited (see [Conditionals](./conditionals.md#pattern-matching)).

<CodeSplitter>
  <template #left>

```python
@dataclass
class User:
    id: int
    first_name: str | None = None
    last_name: str | None = None


match user:
    case User(first_name=None, id=uid) if (
        uid > 10000
    ):
        print("No first name, high ID")
```

  </template>
  <template #right>

```csharp
class User {
  public int Id { get; set; }
  public string? FirstName { get; set; }
  public string? LastName { get; set; }
}

if (user is { FirstName: null, Id: > 10000 }) {
  // FirstName is null and ID is > 10000
}
```

  </template>
</CodeSplitter>

Note the guard: Python patterns match *shapes and literals*, so a comparison like `> 10000` goes in an `if` guard instead of inside the pattern.

Tim Deschryver has [the best writeup on C# pattern matching](https://timdeschryver.dev/blog/pattern-matching-examples-in-csharp#tuple-patterns).

## Nullability with Generics

<CodeSplitter>
  <template #left>

```python
# "Elements are str or None"
names: list[str | None] = ["Ada", None]

# "The list itself may be None"
maybe: list[str] | None = None

ages: dict[str, int | None] = {}
```

  </template>
  <template #right>

```csharp
// List<T> is a standard library type

// "Elements are string or null"
List<string?> names = ["Ada", null];

// "The list itself may be null"
List<string>? maybe = null;

Dictionary<string, int?> ages = new();
```

  </template>
</CodeSplitter>

## Nullability and Pydantic

One Pydantic v2 detail catches people who come from C# records or TypeScript: `str | None` means *nullable*, not *optional*.  A field with no default is still required.

```python
class Profile(BaseModel):
    email: str | None  # Required, but may be None
    nickname: str | None = None  # Optional


Profile(email=None)  # OK
Profile.model_validate({})
# ValidationError: email: Field required
```

In C#, the equivalent is the difference between `string? Email` (must be supplied, may be `null`) and `string? Nickname = null` with a default (or the `required` modifier on a property).  Be explicit in both languages.
