# Demonstrates: star-unpacking to build lists, tuples, and sets
# Guide: docs/pages/basics/destructuring-spread.md#collections
# Run:   uv run python src/python/scripts/basics/destructuring_spread/collection_spread.py
# ruff: noqa: E501
from itertools import chain

mine = ["apple", "banana"]
yours = ["orange", "grape"]

ours = [*mine, *yours]
print(ours)  # ['apple', 'banana', 'orange', 'grape']
print(", ".join(ours))  # apple, banana, orange, grape

# Works with any iterable, and mixes in literals
print([*mine, "kiwi", *yours])
print((*mine, *yours))  # a tuple
print(sorted({*mine, *yours}))  # a set, sorted for stable output

# `[*iterable]` materializes a lazy iterator (like `.ToList()`)
lengths = [*map(len, ours)]
print(lengths)  # [5, 6, 6, 5]

# For big or lazy inputs, chain avoids building an intermediate list
print(list(chain(mine, yours)))
