# Demonstrates: Structural pattern matching with None and attributes
# Guide: docs/pages/basics/nulls.md#pattern-matching-with-none
# Run:   uv run python src/python/scripts/basics/nulls/null_patterns.py
from dataclasses import dataclass


@dataclass
class User:
    id: int
    first_name: str | None = None
    last_name: str | None = None


def describe(user: User) -> str:
    match user:
        case User(first_name=None, id=uid) if uid > 10000:
            return "No first name and a high ID"
        case User(first_name=None):
            return "No first name"
        case _:
            return "Has a first name"


print(describe(User(id=10001)))
print(describe(User(id=5)))
print(describe(User(id=5, first_name="Ada")))
