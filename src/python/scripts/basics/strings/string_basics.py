# Demonstrates: Quotes, f-strings, formatting, and join
# Guide: docs/pages/basics/strings.md#basics
# Run:   uv run python src/python/scripts/basics/strings/string_basics.py

name = "Steve"
other: str = "Also fine; ruff format prefers double quotes"
print(name, other)

# 'c' and "c" are both str; there is no char type
print("c" == "c", len("c"))

first, last = "Ada", "Lovelace"
full = f"{first} {last}"
print(full)

price = 1234.5
print(f"{price:,.2f}")  # 1,234.50
print(f"{name=}")  # name='Steve'

# join lives on the separator
pets = ["Tomi", "Rascal", "Puck"]
print(", ".join(pets))
print(" ada ".strip().upper())
