# Demonstrates: shared behavior on a base class with @final leaf classes
# Guide: docs/pages/basics/unions-and-closed-hierarchies.md#closed-hierarchies-closed
# Run:   uv run python src/python/scripts/basics/unions_and_closed_hierarchies/closed_vehicle.py
# ruff: noqa: E501
from abc import ABC, abstractmethod
from typing import assert_never, final


class Vehicle(ABC):
    def __init__(self, seats: int) -> None:
        self.seats = seats

    @abstractmethod
    def wheels(self) -> int: ...

    def describe(self) -> str:
        return f"{type(self).__name__} with {self.seats} seats"


@final
class Car(Vehicle):
    def wheels(self) -> int:
        return 4


@final
class Suv(Vehicle):
    def wheels(self) -> int:
        return 4


@final
class Minivan(Vehicle):
    def wheels(self) -> int:
        return 4


type AnyVehicle = Car | Suv | Minivan


def category(vehicle: AnyVehicle) -> str:
    match vehicle:
        case Car():
            return "Commuter"
        case Suv() | Minivan():
            return "Family"
        case _:
            assert_never(vehicle)


fleet: list[AnyVehicle] = [Car(5), Suv(7), Minivan(8)]

for vehicle in fleet:
    print(f"{vehicle.describe()} -> {category(vehicle)}")
# Car with 5 seats -> Commuter
# Suv with 7 seats -> Family
# Minivan with 8 seats -> Family

try:
    Vehicle(5)  # ty: ignore[abstract-class-instantiation]
except TypeError as err:
    print(err)
