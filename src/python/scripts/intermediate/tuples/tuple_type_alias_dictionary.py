# Demonstrates: type alias for a tuple and a dict of tuples
# Guide: docs/pages/intermediate/tuples.md#aliased-tuple-types
# Run:   uv run python src/python/scripts/intermediate/tuples/tuple_type_alias_dictionary.py  # noqa: E501
from enum import StrEnum


class Position(StrEnum):
    FRONTEND = "frontend"
    BACKEND = "backend"
    DATABASE = "database"
    INFRA = "infra"


type Candidate = tuple[int, Position]

candidates: dict[str, Candidate] = {
    "Ada": (3, Position.BACKEND),
    "Alan": (4, Position.FRONTEND),
    "Charles": (5, Position.INFRA),
}


def print_candidates(current: dict[str, Candidate]) -> None:
    for key, (yoe, position) in current.items():
        print(f"{key} has {yoe} years of experience and works on {position}")


print_candidates(candidates)
