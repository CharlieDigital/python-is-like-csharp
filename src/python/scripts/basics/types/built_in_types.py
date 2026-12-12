# Demonstrates: Built-in types and how they differ from C#
# Guide: docs/pages/basics/types.md#built-in-types
# Run:   uv run python src/python/scripts/basics/types/built_in_types.py
from decimal import Decimal

# int is arbitrary precision; no overflow
print(2**100)

# float is a 64-bit double (C# `double`)
print(0.1 + 0.2)

# Decimal is the analogue of C# `decimal`
print(Decimal("0.1") + Decimal("0.2"))

# bool is a subclass of int
print(True + True)
print(isinstance(True, int))

# There is no char type; a character is a str of length 1
letter = "A"
print(len(letter), type(letter).__name__)

# bytes vs str
data = "héllo".encode()
print(len("héllo"), len(data))
