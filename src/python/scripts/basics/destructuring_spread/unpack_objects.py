# Demonstrates: no object destructuring; match patterns and __iter__ fill the gap
# Guide: docs/pages/basics/destructuring-spread.md#unpacking-objects
# Run:   uv run python src/python/scripts/basics/destructuring_spread/unpack_objects.py
from collections.abc import Iterator
from dataclasses import astuple, dataclass


@dataclass(frozen=True)
class Person:
    first_name: str
    last_name: str


ada = Person("Ada", "Lovelace")

# ❌ Not valid: dataclasses are not iterable
# first, last = ada  # TypeError: cannot unpack non-iterable Person object

# ✅ Explicit conversion
first, last = astuple(ada)
print(first, last)  # Ada Lovelace

# ✅ A `match` class pattern is real destructuring (positional via __match_args__)
match ada:
    case Person(first_name, last_name):
        print(first_name, last_name)  # Ada Lovelace

# ✅ ...and it can rename by keyword, or take only what you need
match ada:
    case Person(last_name=surname):
        print(surname)  # Lovelace


# For a plain class, add __iter__ (this is Python's `Deconstruct`)
class Contact:
    def __init__(self, first_name: str, last_name: str) -> None:
        self.first_name = first_name
        self.last_name = last_name

    def __iter__(self) -> Iterator[str]:
        yield self.first_name
        yield self.last_name


charles = Contact("Charles", "Babbage")
first_name, last_name = charles
print(first_name, last_name)  # Charles Babbage

# Dicts: pattern-match on keys
payload = {"first_name": "Ada", "last_name": "Lovelace", "nick_name": "Countess"}
match payload:
    case {"first_name": fn, "last_name": ln}:
        print(fn, ln)  # Ada Lovelace
