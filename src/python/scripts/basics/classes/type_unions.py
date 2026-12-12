# Demonstrates: plain `A | B | C` unions with match and assert_never
# Guide: docs/pages/basics/classes.md#type-unions
# Run:   uv run python src/python/scripts/basics/classes/type_unions.py
from dataclasses import dataclass
from enum import Enum, auto
from typing import assert_never


class TrainType(Enum):
    BULLET = auto()
    NORMAL = auto()


@dataclass(frozen=True)
class Car:
    num_seats: int


@dataclass(frozen=True)
class Scooter:
    electric: bool


@dataclass(frozen=True)
class Train:
    type: TrainType


type TransitOption = Car | Scooter | Train


def choose_transit(num_people: int) -> TransitOption:
    if num_people == 1:
        return Scooter(electric=False)
    if num_people < 5:
        return Car(5)
    if num_people < 7:
        return Car(8)
    return Train(TrainType.BULLET)


def describe(option: TransitOption) -> str:
    match option:
        case Car(num_seats=seats):
            return f"Car with {seats} seats"
        case Scooter(electric=electric):
            return f"Scooter is electric: {electric}"
        case Train(type=kind):
            return f"Train type: {kind.name}"
        case _:
            assert_never(option)


print(describe(choose_transit(5)))  # Car with 8 seats
print(describe(choose_transit(1)))  # Scooter is electric: False
print(describe(choose_transit(9)))  # Train type: BULLET
