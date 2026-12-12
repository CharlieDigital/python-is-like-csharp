# Demonstrates: SimpleNamespace, TypedDict, and NamedTuple vs anonymous types
# Guide: docs/pages/basics/classes.md#anonymous-types
# Run:   uv run python src/python/scripts/basics/classes/anonymous_types.py
from types import SimpleNamespace
from typing import NamedTuple, TypedDict

# The quick-and-dirty bag of attributes (untyped; fine for scripts)
contact = SimpleNamespace(first_name="Charles", last_name="Babbage")
print(contact.first_name)  # Charles


# Typed shape for dict-like data (e.g. parsed JSON): no runtime checks
class ContactDict(TypedDict):
    first_name: str
    last_name: str


typed: ContactDict = {"first_name": "Charles", "last_name": "Babbage"}
print(typed["first_name"])  # Charles


# Typed, immutable, tuple-like (closest to a C# named tuple)
class ContactTuple(NamedTuple):
    first_name: str
    last_name: str


named = ContactTuple("Charles", "Babbage")
print(named.first_name, named[1])  # Charles Babbage
