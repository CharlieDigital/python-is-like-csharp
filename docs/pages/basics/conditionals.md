# Conditionals

Both C# and Python support traditional `if` / `else` branching, but they differ in two places that matter.  First, **truthiness**: Python lets any object sit in an `if` (`if items:` is `False` for an empty list), while C# requires an actual `bool` (`if (items.Count > 0)`).  Second, **`switch`**: Python 3.10 added `match`/`case` structural pattern matching, and C# has had `switch` statements, pattern matching, and switch *expressions* for years.

Python's `match` is more limited than C#'s `switch` in one key way: it is a *statement*, not an expression.  It cannot return a value directly, so there is no direct equivalent of a C# switch expression.  We cover the idioms below.

## If-Else

<CodeSplitter>
  <template #left>

```python
if x == 5:
    print("five")
elif x < 5:
    print("small")
elif x % 5 == 0:
    print("multiple")
else:
    print("big")
```

  </template>
  <template #right>

```csharp
if (x == 5) {
  Console.WriteLine("five");
} else if (x < 5) {
  Console.WriteLine("small");
} else if (x % 5 == 0) {
  Console.WriteLine("multiple");
} else {
  Console.WriteLine("big");
}
```

  </template>
</CodeSplitter>

Boolean operators are spelled out in Python: `and`, `or`, `not` instead of `&&`, `||`, `!`.  Python also chains comparisons, which C# does with a pattern:

<CodeSplitter>
  <template #left>

```python
if 0 < x < 100 and y != 10:
    ...
```

  </template>
  <template #right>

```csharp
if (x is > 0 and < 100 && y != 10) {
  // ...
}
```

  </template>
</CodeSplitter>

::: tip
See below for how we can combine *pattern matching* with `if` conditions and `match`.
:::

## Equality and Truthiness

If you're coming from the C# side, the good news is that Python's `==` does not coerce like JavaScript's does.  `5 == "5"` is `False`, and C# would not even compile it.  There are two numeric exceptions to know about: `1 == 1.0` and `True == 1` are both `True` (because `bool` is a subclass of `int`).

The bad news is truthiness.  C# requires a `bool` in a condition, which prevents a whole class of bugs.  Python does not:

|Value|`bool(value)`|
|--|--|
|`None`, `False`|`False`|
|`0`, `0.0`|`False`|
|`""`, `[]`, `{}`, `set()`|`False`|
|`"0"`, `[0]`, `" "`|`True` (non-empty)|

::: warning Truthiness merges `None` and "empty"
`if not email:` is true for `None`, for `""`, and for a custom object that defines `__bool__` to say so.  When you mean `None`, write `is None`.  When you mean empty, write `== ""` or `len(x) == 0`.

Compare to C#, where `if (email == null)` and `if (email == "")` are different questions by construction.
:::

Use `is` for identity (`None`, `True`, `False`, sentinels) and `==` for value equality.

## Match-Case

<CodeSplitter>
  <template #left>

```python
match x:
    case 0:
        print("You win a dollar!")
    case 5:
        print("You win a car!")
    case _:
        print("Play again!")
```

  </template>
  <template #right>

```csharp
switch (x) {
  case 0:
    Console.WriteLine("You win a dollar!");
    break;
  case 5:
    Console.WriteLine("You win a car!");
    break;
  default:
    Console.WriteLine("Play again!");
    break;
}
```

  </template>
</CodeSplitter>

There is no `break` and no fall-through in Python's `match`; the first matching `case` runs and the statement ends.  To share a body across values, use an or-pattern: `case 1 | 2 | 3:`.

::: info `_` is not a variable
In `case _:`, the underscore is the wildcard pattern (C#'s `default` or discard `_`).  A bare name like `case other:` would *capture* the value instead, and it matches anything too, so be careful with typos.
:::

## Ternary

<CodeSplitter>
  <template #left>

```python
y = "yes" if x > 5 else "no"
```

  </template>
  <template #right>

```csharp
var y = x > 5 ? "yes" : "no";
```

  </template>
</CodeSplitter>

## Pattern Matching

C# has two additional ways of representing conditionals.  The first is pattern matching, and Python's `match` covers a good chunk of it, with a `case ... if` guard standing in for the relational patterns (`> 98`).

### Guards

<CodeSplitter>
  <template #left>

```python
match x:
    case n if n > 98:
        print("You got an A+!")
    case n if n >= 90:
        print("You got an A!")
    case _:
        print("You passed!")
```

  </template>
  <template #right>

```csharp
switch (x) {
  case <= 100 when x > 98:
    Console.WriteLine("You got an A+!");
    break;
  case <= 98 when x >= 90:
    Console.WriteLine("You got an A!");
    break;
  default:
    Console.WriteLine("You passed!");
    break;
}
```

  </template>
</CodeSplitter>

::: tip Idiomatic Python: use `if`/`elif` for ranges, `match` for shapes
C# relational patterns (`> 90`, `<= 98`) have no Python equivalent inside a `case`.  Writing `case n if n > 98:` over and over is just an `if`/`elif` chain with extra ceremony.  Python's `match` shines when you are matching on *structure*: literals, tuples, dataclasses, and dicts.
:::

### Tuple and Class Patterns

<CodeSplitter>
  <template #left>

```python
acct = ("Diamond", 100_000)

match acct:
    case ("Diamond", n) if n >= 100_000:
        print("You are a VIP!")
    case ("Gold", n) if n >= 50_000:
        print("You are Gold!")
    case ("Silver", n) if n >= 10_000:
        print("You are Silver!")
    case _:
        print("You are regular.")
# You are a VIP!
```

  </template>
  <template #right>

```csharp
var acct = ("Diamond", 100_000);

if (acct is ("Diamond", >= 100_000)) {
  Console.WriteLine("You are a VIP!");
} else if (acct is ("Gold", >= 50_000)) {
  Console.WriteLine("You are Gold!");
} else if (acct is ("Silver", >= 10_000)) {
  Console.WriteLine("You are Silver!");
} else {
  Console.WriteLine("You are regular.");
}
// You are a VIP!
```

  </template>
</CodeSplitter>

Here again, we use a tuple type, but we can also match on a class.  Python dataclasses support positional and keyword patterns out of the box:

<CodeSplitter>
  <template #left>

```python
@dataclass
class Account:
    name: str
    balance: int


acct = Account("Gigi", 100_000)

match acct:
    case Account(balance=b) if b >= 100_000:
        print(f"{acct.name} is a VIP!")
    case Account(balance=b) if b >= 50_000:
        print(f"{acct.name} is Gold!")
    case _:
        print(f"{acct.name} is regular.")
# Gigi is a VIP!
```

  </template>
  <template #right>

```csharp
var acct = new {
  Name = "Gigi",
  Balance = 100_000
};

if (acct is { Balance: >= 100_000 }) {
  Console.WriteLine($"{acct.Name} is a VIP!");
} else if (acct is { Balance: >= 50_000 }) {
  Console.WriteLine($"{acct.Name} is Gold!");
} else {
  Console.WriteLine($"{acct.Name} is regular.");
}
// "Gigi is a VIP!"
```

  </template>
</CodeSplitter>

## Switch Expressions

The second additional way C# can express conditionals is switch expressions, which *return a value*:

```csharp
var courseGrade = (87, 91, 98) switch {
  ( > 90, > 90, > 95) => "A+",
  ( > 80, > 90, > 90) => "A",
  ( > 80, > 80, > 80) => "B",
  _ => "C"
};

Console.WriteLine(courseGrade); // "A"
```

Python has no switch expression.  Instead, wrap the logic in a small function and `return` from each branch.  For range-based logic like this, plain `if` statements are the idiomatic choice:

```python
type Grade = Literal["A+", "A", "B", "C"]


def course_grade(coursework: int, midterm: int, finals: int) -> Grade:
    if coursework > 90 and midterm > 90 and finals > 95:
        return "A+"
    if coursework > 80 and midterm > 90 and finals > 90:
        return "A"
    if coursework > 80 and midterm > 80 and finals > 80:
        return "B"
    return "C"


print(course_grade(87, 91, 98))  # "A"
```

For simple value-to-value mappings, a `dict` lookup does the same job without any branching at all:

```python
bonus = {"A+": 10, "A": 5}
bonus.get(course_grade(95, 95, 99), 0)  # 10
```

### Exhaustiveness

C# 15 pairs switch expressions with [Unions and Closed Hierarchies](./unions-and-closed-hierarchies.md) for compiler-checked exhaustiveness.  Python gets there with `typing.assert_never`, which `ty` verifies:

```python{8}
def points(grade: Grade) -> int:
    match grade:
        case "A+" | "A":
            return 4
        case "B":
            return 3
        case _:
            assert_never(grade)
# error[type-assertion-failure]: Type `Literal["C"]`
#   is not equivalent to `Never`
```

Add `case "C":` and the error goes away.  If someone later adds `"D"` to `Grade`, `ty` fails the build until the `match` handles it.

Switch expressions have a lot of utility and can condense otherwise complex trees of conditional logic!  They are broken out into more detail in [Switch Expression](../bonus/switch-expression.md).  If you want to explore more, check out [Tim Deschryver's excellent writeup on how powerful patterns and switch expressions are in C#](https://timdeschryver.dev/blog/pattern-matching-examples-in-csharp#tuple-patterns).
