# Demonstrates: tuple and list unpacking, discards, star-targets, and named tuples
# Guide: docs/pages/basics/destructuring-spread.md#unpacking-assignment
# Run:   uv run python src/python/scripts/basics/destructuring_spread/unpack_sequences.py
# ruff: noqa: E501
from typing import NamedTuple

ada = ("Ada", "Lovelace")

first, last = ada
print(first)  # Ada
print(last)  # Lovelace

# 👇 Like C#, unpacking is "all or nothing": the counts must match
# (first,) = ada  # ValueError: too many values to unpack

# ✅ Discard with `_` (a convention, not a keyword)
fn, _ = ada
print(fn)  # Ada

# ✅ Or grab the rest with a star-target
name, *others = ["Ada", "Alan", "Didi", "Tomi"]
print(name, others)  # Ada ['Alan', 'Didi', 'Tomi']

head, *_, tail = [1, 2, 3, 4, 5]
print(head, tail)  # 1 5

# Swap without a temp variable
a, b = 1, 2
a, b = b, a
print(a, b)  # 2 1

# Nested unpacking
(x, y), label = ((3, 4), "point")
print(x, y, label)  # 3 4 point

# Unpacking works in a `for` too
for key, value in {"Ada": 36, "Alan": 41}.items():
    print(key, value)


# Named tuples unpack positionally, and keep their names
class Person(NamedTuple):
    first_name: str
    last_name: str


person = Person("Ada", "Lovelace")
first_name, last_name = person
print(first_name, last_name, person.last_name)  # Ada Lovelace Lovelace
