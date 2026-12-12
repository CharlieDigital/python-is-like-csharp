# Demonstrates: Pydantic discriminated unions to validate JSON at the boundary
# Guide: docs/pages/basics/unions-and-closed-hierarchies.md#validating-json-at-the-boundary
# Run:   uv run python src/python/scripts/basics/unions_and_closed_hierarchies/discriminated_models.py
# ruff: noqa: E501
from typing import Annotated, Literal

from pydantic import BaseModel, Field, TypeAdapter, ValidationError


class Scooter(BaseModel):
    kind: Literal["scooter"] = "scooter"
    electric: bool


class Car(BaseModel):
    kind: Literal["car"] = "car"
    seats: int


class Train(BaseModel):
    kind: Literal["train"] = "train"
    type: Literal["bullet", "normal"]


type TransitOption = Annotated[
    Scooter | Car | Train,
    Field(discriminator="kind"),
]

adapter = TypeAdapter[TransitOption](TransitOption)

transit = adapter.validate_json('{"kind": "car", "seats": 8}')
print(repr(transit))  # Car(kind='car', seats=8)

try:
    adapter.validate_json('{"kind": "plane", "seats": 2}')
except ValidationError as err:
    print(err.errors()[0]["type"])  # union_tag_invalid

print(adapter.dump_json(Train(type="bullet")).decode())
