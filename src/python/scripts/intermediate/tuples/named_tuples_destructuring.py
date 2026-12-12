# Demonstrates: NamedTuple fields, index access, and unpacking
# Guide: docs/pages/intermediate/tuples.md#named-tuples
# Run:   uv run python src/python/scripts/intermediate/tuples/named_tuples_destructuring.py  # noqa: E501
from enum import StrEnum
from typing import NamedTuple


class Position(StrEnum):
    FRONTEND = "frontend"
    BACKEND = "backend"
    DATABASE = "database"
    INFRA = "infra"


class Candidate(NamedTuple):
    name: str
    position: Position


ada = Candidate("Ada", Position.BACKEND)
alan = Candidate("Alan", Position.FRONTEND)
charles = Candidate(name="Charles", position=Position.INFRA)

print(ada.name)  # "Ada" (by name)
print(ada[0])  # "Ada" (by index; still a tuple)

candidate_name, position = alan
print(candidate_name)  # "Alan"

# A NamedTuple *is* a tuple, so it works anywhere a tuple does
plain: tuple[str, Position] = charles
print(plain)

# Immutable: assigning a field raises AttributeError
try:
    ada.name = "Ada Lovelace"  # ty: ignore[invalid-assignment]
except AttributeError as e:
    print(f"frozen: {e}")

# Make a modified copy instead (like a `with` expression on a record)
ada2 = ada._replace(name="Ada Lovelace")
print(ada2)
