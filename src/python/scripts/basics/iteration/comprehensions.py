# Demonstrates: Comprehensions and generator expressions vs LINQ
# Guide: docs/pages/basics/iteration.md#comprehensions
# Run:   uv run python src/python/scripts/basics/iteration/comprehensions.py

numbers = [1, 2, 3, 4, 5, 6]

# LINQ: numbers.Where(n => n % 2 == 0).Select(n => n * n)
squares = [n * n for n in numbers if n % 2 == 0]
print(squares)

# Not idiomatic: map/filter with lambdas
print(list(map(lambda n: n * n, filter(lambda n: n % 2 == 0, numbers))))

# dict and set comprehensions
print({n: n * n for n in numbers[:3]})
print({n % 3 for n in numbers})

# A generator expression is lazy, like deferred LINQ
lazy = (n * n for n in numbers)
print(next(lazy), sum(lazy))
