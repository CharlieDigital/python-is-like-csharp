# Demonstrates: ConfigDict(extra="forbid") rejects unmapped JSON members
# Guide: docs/pages/advanced/json-serialization.md#constraining-serialization
# Run:   uv run python src/python/scripts/advanced/json_serialization/forbid_extra_fields.py  # noqa: E501

from pydantic import BaseModel, ConfigDict, ValidationError


class Vehicle(BaseModel):
    # 👇 Applies to every subclass too
    model_config = ConfigDict(extra="forbid")

    max_seats: int


class Car(Vehicle):
    max_seats: int = 4


class Suv(Vehicle):
    max_seats: int = 6
    has_3rd_row: bool = True


json = Suv().model_dump_json()

print(json)

try:
    Car.model_validate_json(json)
except ValidationError as ex:
    error = ex.errors()[0]
    print(error["type"], error["loc"], error["msg"])
    # extra_forbidden ('has_3rd_row',) Extra inputs are not permitted
