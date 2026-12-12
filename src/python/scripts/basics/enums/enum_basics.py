# Demonstrates: Enum, IntEnum, StrEnum, and auto()
# Guide: docs/pages/basics/enums.md#basics
# Run:   uv run python src/python/scripts/basics/enums/enum_basics.py
from enum import Enum, IntEnum, StrEnum, auto


# Using default values
class Status(Enum):
    DEFAULT = auto()
    QUEUED = auto()
    PROCESSING = auto()
    COMPLETED = auto()
    SUCCESS = auto()
    ERROR = auto()


# Using explicit values
class Priority(IntEnum):
    DEFAULT = 5
    QUEUED = 10
    PROCESSING = 15
    COMPLETED = 20
    SUCCESS = 25
    ERROR = 30


class Color(StrEnum):
    RED = auto()
    GREEN = auto()


print(Status.QUEUED, Status.QUEUED.value)
print(Priority.QUEUED == 10, Status.QUEUED == 2)
print(Color.RED, Color.GREEN == "green")
print(list(Priority)[:2])

# Lookup by value raises on junk (a C# cast does not)
print(Priority(10))
try:
    Priority(99)
except ValueError as err:
    print(err)
