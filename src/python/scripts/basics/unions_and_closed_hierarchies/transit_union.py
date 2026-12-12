# Demonstrates: plain class unions, isinstance and match patterns, exhaustive match
# Guide: docs/pages/basics/unions-and-closed-hierarchies.md#type-unions-union
# Run:   uv run python src/python/scripts/basics/unions_and_closed_hierarchies/transit_union.py
# ruff: noqa: E501
from dataclasses import dataclass
from enum import Enum, auto
from typing import assert_never


class TrainType(Enum):
    BULLET = auto()
    NORMAL = auto()


@dataclass(frozen=True)
class Scooter:
    electric: bool


@dataclass(frozen=True)
class Car:
    seats: int


@dataclass(frozen=True)
class Train:
    type: TrainType


# 👇 One line; no `kind` tags
type TransitOption = Scooter | Car | Train


def choose_transit(num_people: int) -> TransitOption:
    match num_people:
        case 1:
            return Scooter(electric=True)
        case n if n < 5:
            return Car(5)
        case n if n < 7:
            return Car(8)
        case _:
            return Train(TrainType.BULLET)


def describe(transit: TransitOption | None) -> str:
    match transit:
        case Scooter(electric=electric):
            return f"Scooter (electric: {electric})"
        case Car(seats=seats):
            return f"Car with {seats} seats"
        case Train(type=kind):
            return f"{kind.name.title()} train"
        case None:
            return "Nothing selected"
        case _:
            assert_never(transit)


transit = choose_transit(6)
print(isinstance(transit, Car) and transit.seats == 8)  # True
print(isinstance(transit, Scooter))  # False
print(isinstance(transit, Car | Train))  # True (unions work with isinstance)

print(describe(choose_transit(7)))  # Bullet train
print(describe(choose_transit(6)))  # Car with 8 seats
print(describe(choose_transit(1)))  # Scooter (electric: True)
print(describe(None))  # Nothing selected
