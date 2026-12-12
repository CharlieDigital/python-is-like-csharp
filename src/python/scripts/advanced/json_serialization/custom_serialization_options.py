# Demonstrates: enum labels, camelCase aliases, per-field aliases, and excluded fields
# Guide: docs/pages/advanced/json-serialization.md#customizing-serialization
# Run:   uv run python src/python/scripts/advanced/json_serialization/custom_serialization_options.py  # noqa: E501

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class VehicleType(StrEnum):
    CAR = "car"
    SUV = "suv"
    MINIVAN = "minivan"


class Driver(BaseModel):
    # 👇 snake_case in Python, camelCase on the wire
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    name: str
    vehicle_type: VehicleType


# Set it once on a base class instead of on every model
class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        serialize_by_alias=True,  # Pydantic 2.11+: no `by_alias=True` needed
    )


class GlobalDriver(CamelModel):
    name: str
    vehicle_type: VehicleType


class NamedDriver(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(alias="driverName")
    vehicle_type: VehicleType = Field(alias="vehicleClass")


class LicensedDriver(Driver):
    license_number: str = Field(exclude=True)  # 👈 Erased from JSON


driver = Driver(name="Ada", vehicle_type=VehicleType.SUV)

print(driver.model_dump_json())
# {"name":"Ada","vehicle_type":"suv"}

print(driver.model_dump_json(by_alias=True))
# {"name":"Ada","vehicleType":"suv"}

print(GlobalDriver(name="Ada", vehicle_type=VehicleType.SUV).model_dump_json())
# {"name":"Ada","vehicleType":"suv"}

named = NamedDriver(name="Alan", vehicle_type=VehicleType.CAR)

print(named.model_dump_json(by_alias=True))
# {"driverName":"Alan","vehicleClass":"car"}

licensed = LicensedDriver(
    name="Charles", license_number="12345", vehicle_type=VehicleType.MINIVAN
)

print(licensed.model_dump_json(by_alias=True))
# {"name":"Charles","vehicleType":"minivan"}

back = Driver.model_validate_json('{"name":"Ada","vehicleType":"suv"}')

print(back)  # name='Ada' vehicle_type=<VehicleType.SUV: 'suv'>
