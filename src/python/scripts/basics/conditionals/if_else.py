# Demonstrates: if/elif/else, ternary, and chained comparisons
# Guide: docs/pages/basics/conditionals.md#if-else
# Run:   uv run python src/python/scripts/basics/conditionals/if_else.py

x = 10
y = 10

if x == 5:
    print("five")
elif x < 5:
    print("small")
elif x % 5 == 0:
    print("multiple")
else:
    print("big")

label = "yes" if x > 5 else "no"
print(label)

# Chained comparison (C#: `x is > 0 and < 100`)
if 0 < x < 100 and y != 10:
    print("in range")
else:
    print("out of range or y is 10")

# and / or / not instead of && / || / !
print(x > 5 and not y < 5 or x == 0)
