# Demonstrates: TypeAdapter with structural and discriminated unions
# Guide: docs/pages/advanced/json-serialization.md#unions
# Run:   uv run python src/python/scripts/advanced/json_serialization/unions.py

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError


class Strict(BaseModel):
    # The shape must match exactly; extra fields are an error
    model_config = ConfigDict(extra="forbid")


class Scooter(Strict):
    electric: bool


class Car(Strict):
    seats: int


class Train(Strict):
    type: Literal["bullet", "normal"]


# 👇 No tag: Pydantic tries each member and picks the one that validates
type TransitOption = Scooter | Car | Train

transit_adapter = TypeAdapter[TransitOption](TransitOption)

transit = transit_adapter.validate_json('{"seats":8}')

print(transit)  # seats=8
print(isinstance(transit, Car))  # True
print(transit_adapter.dump_json(transit).decode())  # {"seats":8}


# 👇 Tagged: faster, and the error message names the right member
class Card(BaseModel):
    kind: Literal["card"]
    last_four: str


class Bank(BaseModel):
    kind: Literal["bank"]
    account: str


Payment = Annotated[Card | Bank, Field(discriminator="kind")]
payment_adapter = TypeAdapter[Card | Bank](Payment)

payment = payment_adapter.validate_json('{"kind":"bank","account":"ACME-1"}')

print(payment)  # kind='bank' account='ACME-1'

try:
    payment_adapter.validate_json('{"kind":"crypto"}')
except ValidationError as ex:
    print(ex.errors()[0]["type"])  # union_tag_invalid
