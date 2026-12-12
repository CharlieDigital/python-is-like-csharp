# Demonstrates: generator expressions are lazy (like deferred LINQ) and one-shot
# Guide: docs/pages/intermediate/linq.md#lazy-vs-eager
# Run:   uv run python src/python/scripts/intermediate/linq/lazy_vs_eager.py


def noisy(n: int) -> int:
    print(f"visit {n}")
    return n


# Generator expression: nothing runs yet (deferred execution)
lazy = (noisy(n) for n in range(3))
print("built")

first = next(lazy)  # "visit 0"
print(f"first = {first}")

rest = list(lazy)  # "visit 1", "visit 2"
print(f"rest = {rest}")

# Unlike a LINQ query, a generator is single-use
print(f"again = {list(lazy)}")  # []

# List comprehension: eager, runs everything now (like .ToList())
eager = [noisy(n) for n in range(3)]
print("built eagerly")
print(f"eager = {eager}, again = {eager}")
