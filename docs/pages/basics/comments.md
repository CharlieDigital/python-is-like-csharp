# Comments

Python and C# both use a line comment that runs to the end of the line: `#` in Python and `//` in C#.  Python has no block comment at all.  C# has `/* */`.

The bigger difference is documentation.  C# has **XML documentation comments**, written with `///`, which the compiler can turn into an XML file that feeds IntelliSense and API doc generators (`/// <summary>Describes a method</summary>`).  Python has **docstrings**: a string literal as the first statement of a module, class, or function.  A docstring is not a comment.  It is an actual `str` stored in `__doc__`, available at runtime to `help()`, IDEs, and frameworks like FastAPI and Pydantic.

## Inline

<CodeSplitter>
  <template #left>

```python
# Single line
if x == y:
    pass

if x == y:
    pass  # Single line
```

  </template>
  <template #right>

```csharp
// Single line
if (x == y) { }

if (x == y) { } // Single line
```

  </template>
</CodeSplitter>

## Block

<CodeSplitter>
  <template #left>

```python
# Python has no block comment.
# Stack single-line comments
# like this instead.
if a == b:
    pass
```

  </template>
  <template #right>

```csharp
/*
Block comment
*/
if (a == b) { }

if (a == b) { /* Inline block comment */ }
```

  </template>
</CodeSplitter>

::: warning A bare string is not a block comment
You will see people comment out Python code with a triple-quoted string.  Do not.  It is an expression statement that Python evaluates and throws away, and no linter will warn you.  Worse, it looks like a docstring when it sits at the top of a function.  Use `#` on every line; every editor can toggle a selection with one shortcut.
:::

## Class and Function

<CodeSplitter>
  <template #left>

```python
def add(a: int, b: int) -> int:
    """Add two numbers.

    Args:
        a: First number.
        b: Second number.

    Returns:
        The sum of a and b.
    """
    return a + b
```

  </template>
  <template #right>

```csharp
/// <summary>
/// Adds two numbers
/// </summary>
/// <param name="a">First number</param>
/// <param name="b">Second number</param>
/// <returns>The sum of a and b</returns>
int Add(int a, int b) {
  return a + b;
}
```

  </template>
</CodeSplitter>

::: tip Idiomatic Python: do not repeat the types in the docstring
The signature already says `a: int`.  Docstrings in the [Google style](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings) (shown above), NumPy style, or reStructuredText all list names only.  Pick one per project and let `ruff`'s `D` (pydocstyle) rules enforce it.  A one-line docstring (`"""Add two numbers."""`) is fine when the signature says the rest.
:::

::: warning
Because C# comments are XML, they cannot contain `<`, `>`, `&`, and a few other XML entities.  Use `&lt;`, `&gt;`, or `&amp;` if you must.  But generally, consider alternative ways of representation.  Python docstrings are plain text, so there is no such issue.
:::

::: tip
It is very tedious to type out the XML!  So get an extension for your IDE that does it automatically when you type `///`.  In Python, editors expand `"""` into a docstring skeleton for you.
:::

Docstrings are live objects, so tools can read them at runtime:

```python
add.__doc__  # The raw docstring
help(add)  # Formatted for the terminal
inspect.getdoc(add)  # Cleaned and de-indented
```

FastAPI, Litestar, and Pydantic all read docstrings and `Field(description=...)` to fill in the OpenAPI document.  See [OpenAPI bindings](../how-to/openapi-bindings.md) for the C# side, where XML comments flow into the API documentation.

## Inheriting Docs

C# provides really nice tooling that helps with comment and documentation reuse [via `<inheritdoc />` and `<include />`](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/xmldoc/recommended-tags#reuse-documentation-text).

This can make it painless to keep the comment chain across your generated classes that inherit from a base class as well as normal inheritance chains.

Python does this at runtime with no extra markup.  `inspect.getdoc` walks up the class hierarchy until it finds a docstring:

<CodeSplitter>
  <template #left>

```python
class MobileDevice:
    def call(self, recipient: int) -> str:
        """Call a phone number."""
        return f"Calling: {recipient}"


class AndroidPhone(MobileDevice):
    def call(self, recipient: int) -> str:
        return super().call(recipient)


AndroidPhone.call.__doc__  # None
inspect.getdoc(AndroidPhone.call)
# "Call a phone number."
```

  </template>
  <template #right>

```csharp
class MobileDevice {
  /// <summary>Call a phone number.</summary>
  public virtual string Call(int recipient) =>
    $"Calling: {recipient}";
}

class AndroidPhone : MobileDevice {
  /// <inheritdoc />
  public override string Call(int recipient) =>
    base.Call(recipient);
}
```

  </template>
</CodeSplitter>

## Comments That Tools Read

Some comments are instructions to a tool.  The C# equivalents are `#pragma warning disable` and `[SuppressMessage]`.

|Python|C#|Purpose|
|--|--|--|
|`# ty: ignore[invalid-argument-type]`|`#pragma warning disable CS8604`|Silence one type checker diagnostic|
|`# noqa: E501`|`#pragma warning disable IDE0055`|Silence one lint rule|
|`# TODO: ...`|`// TODO: ...`|Picked up by IDE task lists|

::: tip Idiomatic Python: scope your ignores
Always name the rule (`# ty: ignore[rule]`, `# noqa: E501`).  A bare `# type: ignore` hides *every* error on the line, and `ty` can report an ignore that no longer suppresses anything so that stale ones get cleaned up.
:::
