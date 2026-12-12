# Demonstrates: Multi-line strings and interpolation
# Guide: docs/pages/basics/strings.md#multi-line
# Run:   uv run python src/python/scripts/basics/strings/multiline.py
from inspect import cleandoc

greeting = "Hello!"

html = """
  <div>
    <p>Hello!</p>
  </div>
"""
print(html)

# Indentation is kept; strip it explicitly
tidy = cleandoc(
    f"""
    <div>
      <p>{greeting}</p>
    </div>
    """
)
print(tidy)
