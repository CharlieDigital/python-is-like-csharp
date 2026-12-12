# Demonstrates: Enum serialization with Pydantic
# Guide: docs/pages/basics/enums.md#serialization
# Run:   uv run python src/python/scripts/basics/enums/enum_json.py
from enum import IntEnum, StrEnum
from typing import Literal

from pydantic import BaseModel, ValidationError


class Status(IntEnum):
    QUEUED = 1
    COMPLETED = 4


class Stage(StrEnum):
    QUEUED = "queued"
    COMPLETED = "completed"


class Job(BaseModel):
    name: str
    status: Status
    stage: Stage


job1 = Job(name="job1", status=Status.COMPLETED, stage=Stage.COMPLETED)
print(job1.model_dump_json())

# Parsing validates the value
print(Job.model_validate_json('{"name":"j","status":1,"stage":"queued"}'))

try:
    Job.model_validate_json('{"name":"j","status":99,"stage":"queued"}')
except ValidationError as err:
    print(err.errors()[0]["type"])

# Literal is the lightweight alternative for small closed sets
type Mode = Literal["fast", "safe"]


class Run(BaseModel):
    mode: Mode


print(Run(mode="fast"))
