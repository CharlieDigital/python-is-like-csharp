# Demonstrates: generic Option[T] and Result[T, E] with PEP 695 and match
# Guide: docs/pages/basics/unions-and-closed-hierarchies.md#generic-unions
# Run:   uv run python src/python/scripts/basics/unions_and_closed_hierarchies/option_result.py
# ruff: noqa: E501
from dataclasses import dataclass
from typing import assert_never


@dataclass(frozen=True)
class Contact:
    first_name: str
    last_name: str


@dataclass(frozen=True)
class Nothing:
    pass


@dataclass(frozen=True)
class Some[T]:
    value: T


type Option[T] = Some[T] | Nothing


def find_contact(first_name: str) -> Option[Contact]:
    if first_name == "Ada":
        return Some(Contact("Ada", "Lovelace"))
    return Nothing()


def greet(result: Option[Contact]) -> str:
    match result:
        case Some(value=contact):
            return f"Hello, {contact.first_name}"
        case Nothing():
            return "Who?"
        case _:
            assert_never(result)


print(greet(find_contact("Ada")))  # Hello, Ada
print(greet(find_contact("Alan")))  # Who?


# ✅ Idiomatic Python: `T | None` IS the option type
def find_contact_idiomatic(first_name: str) -> Contact | None:
    return Contact("Ada", "Lovelace") if first_name == "Ada" else None


print(find_contact_idiomatic("Alan"))  # None


# Result[T, E]: when the "nothing" case needs to explain itself
@dataclass(frozen=True)
class Ok[T]:
    value: T


@dataclass(frozen=True)
class Err[E]:
    error: E


type Result[T, E] = Ok[T] | Err[E]


def parse_seats(raw: str) -> Result[int, str]:
    if raw.isdigit():
        return Ok(int(raw))
    return Err(f"not a number: {raw!r}")


for raw in ("8", "eight"):
    match parse_seats(raw):
        case Ok(value=seats):
            print("seats:", seats)
        case Err(error=message):
            print("error:", message)
