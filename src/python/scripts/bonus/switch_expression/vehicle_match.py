# Demonstrates: match statements, exhaustiveness with assert_never, and dict lookups
# Guide: docs/pages/bonus/switch-expression.md#exhaustive-checks
# Run:   uv run python src/python/scripts/bonus/switch_expression/vehicle_match.py

from dataclasses import dataclass
from typing import Literal, assert_never, final

type VehicleOption = Literal["car", "suv", "minivan"]


@final
class Car: ...


@final
class Suv: ...


@final
class Minivan: ...


type Vehicle = Car | Suv | Minivan


@dataclass
class Request:
    vehicle: VehicleOption
    passenger_count: int


request = Request(vehicle="suv", passenger_count=5)

# 1. The dict version: the closest thing to an expression
vehicles: dict[VehicleOption, type[Vehicle]] = {
    "car": Car,
    "suv": Suv,
    "minivan": Minivan,
}
vehicle: Vehicle = vehicles[request.vehicle]()


# 2. `match` is a statement, so wrap it in a function to get a value
def create_vehicle(option: VehicleOption) -> Vehicle:
    match option:
        case "car":
            return Car()
        case "suv":
            return Suv()
        case "minivan":
            return Minivan()
        case _ as unreachable:
            assert_never(unreachable)  # Add an option and `ty` flags this


vehicle2 = create_vehicle(request.vehicle)


# 3. Switching on types
def label(vehicle: Vehicle) -> str:
    match vehicle:
        case Car():
            return "Your car is arriving soon"
        case Suv():
            return "Your SUV is arriving soon"
        case Minivan():
            return "Your minivan is arriving soon"
        case _ as unreachable:
            assert_never(unreachable)


print(label(vehicle))  # Your SUV is arriving soon...
print(label(vehicle2))


# 4. Patterns on tuples: guards stand in for C# relational patterns
def pick(passengers: int, luggage: int) -> Vehicle:
    match (passengers, luggage):
        case (pax, bags) if pax > 6 and bags > 8:
            return Minivan()
        case (pax, bags) if pax > 4 and bags > 4:
            return Suv()
        case _:
            return Car()


print(type(pick(5, 6)).__name__)  # Suv
