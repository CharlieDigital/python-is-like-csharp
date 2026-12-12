# Demonstrates: Final and frozen dataclasses as the `const` / immutable wrapper
# Guide: docs/pages/basics/classes.md#record-classes
# Run:   uv run python src/python/scripts/basics/classes/const_wrapper.py
from dataclasses import FrozenInstanceError, dataclass
from typing import Final

MAX_COST: Final = 5  # ty flags reassignment; Python itself does not
# MAX_COST += 1  # ❌ error: cannot assign to final name


@dataclass(frozen=True)
class Cost:
    amount: int


cost = Cost(5)  # The value is immutable; the name `cost` can still be rebound
try:
    cost.amount += 1  # ty: ignore[invalid-assignment]
except FrozenInstanceError:
    print("Cost.amount is read-only")

print(MAX_COST, cost)
