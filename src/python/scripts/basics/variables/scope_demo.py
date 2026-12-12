# Demonstrates: Python has function scope, not block scope
# Guide: docs/pages/basics/variables.md#scope
# Run:   uv run python src/python/scripts/basics/variables/scope_demo.py

last = -1
for i in range(3):
    last = i

print(last)  # 2: `last` and `i` survive the loop
print(i)

if True:
    inner = "still visible"

print(inner)
