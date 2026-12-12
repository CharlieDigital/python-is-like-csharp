# Demonstrates: Annotations are not enforced at runtime; Pydantic enforces them
# Guide: docs/pages/basics/types.md#runtime-types-and-pydantic
# Run:   uv run python src/python/scripts/basics/types/runtime_types.py
from pydantic import BaseModel, ValidationError


def add(a: int, b: int) -> int:
    return a + b


# `ty` rejects this call, but Python runs it anyway
print(add("1", "2"))  # ty: ignore[invalid-argument-type]


class Candidate(BaseModel):
    email: str
    yoe: int


ada = Candidate(email="ada@example.com", yoe=10)
print(ada)

try:
    Candidate.model_validate({"email": "ada@example.com", "yoe": "ten"})
except ValidationError as err:
    print(err.error_count(), err.errors()[0]["type"])
