# Demonstrates: Inferred types, annotations, and constants
# Guide: docs/pages/basics/variables.md#inferred-types
# Run:   uv run python src/python/scripts/basics/variables/inferred_types.py
from typing import Final

x = 1  # Inferred as int
print(type(x).__name__)

# Explicit annotations
count: int = 1
label: str = ""
print(count, repr(label))

# A constant by convention; `ty` flags reassignment
MAX_RETRIES: Final = 3
print(MAX_RETRIES)

# Rebinding to another type is legal at runtime
y = 1
y = "one"
print(y)
