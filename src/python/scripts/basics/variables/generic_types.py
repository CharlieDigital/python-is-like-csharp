# Demonstrates: Generic types and collection initialization
# Guide: docs/pages/basics/variables.md#generic-types
# Run:   uv run python src/python/scripts/basics/variables/generic_types.py
from dataclasses import dataclass


@dataclass
class User:
    name: str


@dataclass
class Result[T]:
    value: T


def get_user() -> Result[User]:
    return Result(User("Ada Lovelace"))


x: Result[User] = get_user()
print(x)

pets = ["Bird", "Cat", "Dog"]
copy = [*pets]
copy.append("Fish")
print(pets, copy)
