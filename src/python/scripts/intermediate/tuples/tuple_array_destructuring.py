# Demonstrates: tuples as return values and unpacking in a for loop
# Guide: docs/pages/intermediate/tuples.md#basics
# Run:   uv run python src/python/scripts/intermediate/tuples/tuple_array_destructuring.py  # noqa: E501
from enum import StrEnum


class Position(StrEnum):
    FRONTEND = "frontend"
    BACKEND = "backend"
    DATABASE = "database"
    INFRA = "infra"


def get_candidates() -> list[tuple[str, Position]]:
    return [
        ("Ada", Position.BACKEND),
        ("Alan", Position.FRONTEND),
        ("Charles", Position.INFRA),
    ]


# Unpack each tuple right in the loop header
for name, position in get_candidates():
    print(f"{name}: {position}")
