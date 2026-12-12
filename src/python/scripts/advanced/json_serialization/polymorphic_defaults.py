# Demonstrates: Pydantic ignores extra JSON fields by default
# Guide: docs/pages/advanced/json-serialization.md#basics
# Run:   uv run python src/python/scripts/advanced/json_serialization/polymorphic_defaults.py  # noqa: E501

from pydantic import BaseModel


class Vehicle(BaseModel):
    max_seats: int


class Car(Vehicle):
    max_seats: int = 4


class Suv(Vehicle):
    max_seats: int = 6
    has_3rd_row: bool = True


suv = Suv()
json = suv.model_dump_json()

print(json)  # {"max_seats":6,"has_3rd_row":true}

car = Car.model_validate_json(json)

print(car)  # max_seats=6 (the extra field was silently dropped)
