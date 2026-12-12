# Demonstrates: Comments and docstrings (compare to C# XML docs)
# Guide: docs/pages/basics/comments.md#class-and-function
# Run:   uv run python src/python/scripts/basics/comments/docstrings.py
import inspect

x = 1
y = 1

# Single line
if x == y:
    pass

if x == y:
    pass  # Single line

# There is no block comment; stack `#` lines
# like this when you need more than one line.


def add(a: int, b: int) -> int:
    """Add two numbers.

    Args:
        a: First number.
        b: Second number.

    Returns:
        The sum of a and b.
    """
    return a + b


print(add(1, 2))
print(add.__doc__ is not None)
doc = inspect.getdoc(add)
if doc:
    print(doc.splitlines()[0])
