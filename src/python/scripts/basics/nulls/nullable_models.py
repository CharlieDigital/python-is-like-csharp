# Demonstrates: Required-but-nullable vs optional fields in Pydantic
# Guide: docs/pages/basics/nulls.md#nullability-and-pydantic
# Run:   uv run python src/python/scripts/basics/nulls/nullable_models.py
from pydantic import BaseModel, ValidationError


class Profile(BaseModel):
    email: str | None  # Required, but may be None
    nickname: str | None = None  # Optional


print(Profile(email=None))
print(Profile(email="ada@example.com", nickname="Ada"))

try:
    Profile.model_validate({})
except ValidationError as err:
    print(err.errors()[0]["loc"], err.errors()[0]["type"])

# Nullability with generics
names: list[str | None] = ["Ada", None]
maybe_names: list[str] | None = None
print(names, maybe_names)
