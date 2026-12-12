# Demonstrates: Immutability with frozen dataclasses (C# `record` analogue)
# Guide: docs/pages/basics/variables.md#constants-and-immutability
# Run:   uv run python src/python/scripts/basics/variables/immutability.py
from dataclasses import FrozenInstanceError, dataclass, replace


@dataclass(frozen=True)
class Candidate:
    name: str
    yoe: int


ada = Candidate("Ada Lovelace", 10)

try:
    ada.yoe = 11  # ty: ignore[invalid-assignment]
except FrozenInstanceError:
    print("Frozen: cannot assign")

# The equivalent of a C# `with` expression
senior = replace(ada, yoe=11)
print(ada, senior)
