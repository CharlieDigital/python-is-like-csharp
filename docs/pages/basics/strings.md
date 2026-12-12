# Strings

In Python, strings are represented by the `str` type and are immutable sequences of Unicode *code points*.  Strings are defined using single (`'`) or double (`"`) quotes with identical meaning (formatters like `ruff format` prefer double), and triple quotes (`"""`) for multi-line text.  Prefix a string with `f` to interpolate (`f"Hello, {name}!"`).  There is no distinct `char` type; a single character is a `str` of length one (`letter = "A"`).

C# also has an immutable `string` type, which is a sequence of UTF-16 code units.  Strings are defined using double quotes (`string message = "Hello";`) and support interpolation with `$` (`$"Hello, {name}!"`).  Unlike Python, C# has a distinct `char` type for single characters (`char letter = 'A';`), which uses single quotes and represents a single UTF-16 unit rather than a string.  This distinction is important because `char` is a value type, while `string` is a reference type.

## Basics

<CodeSplitter>
  <template #left>

```python
name = "Steve"
name: str = "Steve"
```

  </template>
  <template #right>

```csharp
var name = "Steve";
string name = "Steve";
```

  </template>
</CodeSplitter>

::: tip
In C#, the `''` is a designator for a `char` or character type (as opposed to `""` for `string` types).
-  `'c'` is the `char` type representation of `c`
-  `"c"` is the `string` type representation of `c`

In Python, `'c'` and `"c"` are the *same* thing: a `str` of length 1.
:::

## Multi Line

<CodeSplitter>
  <template #left>

```python
html = """
  <div>
    <p>Hello!</p>
  </div>
"""
# Indentation is part of the string
```

  </template>
  <template #right>

```csharp
var html = """
  <div>
    <p>Hello!</p>
  </div>
  """; // Note the left alignment.
```

  </template>
</CodeSplitter>

The raw string literal in C# strips the indentation up to the closing `"""` for you.  Python keeps every space, so strip it explicitly with [`inspect.cleandoc`](https://docs.python.org/3/library/inspect.html#inspect.cleandoc) or [`textwrap.dedent`](https://docs.python.org/3/library/textwrap.html#textwrap.dedent) when it matters.

::: info
See more about C#'s [multi-line literals](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/tokens/raw-string).
:::

## Interpolation

<CodeSplitter>
  <template #left>

```python
name = f"{first} {last}"

html = f"""
  <div>
    <p>{greeting}</p>
  </div>
"""

price = 1234.5
f"{price:,.2f}"  # 1,234.50
f"{name=}"  # name='Ada Lovelace'
```

  </template>
  <template #right>

```csharp
var name = $"{first} {last}";

var html = $"""
  <div>
    <p>{greeting}</p>
  </div>
  """;

var price = 1234.5;
var s = $"{price:N2}"; // 1,234.50
// No equivalent of {name=}
```

  </template>
</CodeSplitter>

::: tip Idiomatic Python: f-strings, always
You will see `"Hello, %s" % name` and `"Hello, {}".format(name)` in older code.  Do not write new code that way.  f-strings are faster, shorter, and checked by `ty`.  The one exception is logging, where you pass arguments lazily: `logger.info("Created %s", email)`.
:::

## Substrings

Python slices use `[start:stop]`, with negative numbers counting from the end.  C# uses [ranges and indices](https://learn.microsoft.com/en-us/dotnet/csharp/tutorials/ranges-indexes) with `^` for "from the end".

<CodeSplitter>
  <template #left>

```python
name = "Juan"
a = name[0:1]  # J
b = name[:1]  # J
c = name[-2]  # a
d = name[-2:]  # an
e = name[1:-2]  # u
```

  </template>
  <template #right>

```csharp
var name = "Juan";
var a = name[0..1]; // J
var b = name[..1]; // J
var c = name[^2]; // a
var d = name[^2..]; // an
var e = name[1..^2]; // u
```

  </template>
</CodeSplitter>

::: warning Slices forgive, indexes do not
In Python, `"Juan"[1:100]` returns `"uan"` quietly, while `"Juan"[100]` raises `IndexError`.  In C#, `"Juan"[1..100]` throws `ArgumentOutOfRangeException`.  Be careful when porting code that relied on the forgiving slice.
:::

::: info
Learn more about C# [ranges and indices](https://learn.microsoft.com/en-us/dotnet/csharp/tutorials/ranges-indexes)
:::

## Common Methods

Most `str` methods have a direct C# twin.  The one that trips people up is `join`: in Python it lives on the *separator*.

<CodeSplitter>
  <template #left>

```python
pets = ["Tomi", "Rascal", "Puck"]

", ".join(pets)  # Tomi, Rascal, Puck
"  ada ".strip()  # "ada"
"ada".upper()  # "ADA"
"a,b".split(",")  # ["a", "b"]
"Ada" in "Ada Lovelace"  # True
"Ada Lovelace".startswith("Ada")
```

  </template>
  <template #right>

```csharp
string[] pets = ["Tomi", "Rascal", "Puck"];

string.Join(", ", pets); // Tomi, Rascal, Puck
"  ada ".Trim(); // "ada"
"ada".ToUpper(); // "ADA"
"a,b".Split(","); // ["a", "b"]
"Ada Lovelace".Contains("Ada"); // true
"Ada Lovelace".StartsWith("Ada");
```

  </template>
</CodeSplitter>

## Unicode

Because Python counts code points and C# counts UTF-16 units, the length of a string with an emoji differs:

<CodeSplitter>
  <template #left>

```python
wave = "👋"

len(wave)  # 1
len(wave.encode())  # 4 (UTF-8 bytes)
```

  </template>
  <template #right>

```csharp
using System.Text;

var wave = "👋";

var units = wave.Length; // 2 (UTF-16)
Encoding.UTF8.GetByteCount(wave); // 4
```

  </template>
</CodeSplitter>

::: tip
If you need to count what a user sees as "one character" (a flag emoji, an accented letter built from combining marks) neither `len(...)` nor `.Length` is right.  In C#, use `System.Globalization.StringInfo`; in Python, use the [`grapheme`](https://pypi.org/project/grapheme/) package.
:::
