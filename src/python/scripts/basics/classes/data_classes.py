# Demonstrates: frozen dataclass and Pydantic BaseModel as C# record equivalents
# Guide: docs/pages/basics/classes.md#record-classes
# Run:   uv run python src/python/scripts/basics/classes/data_classes.py
from dataclasses import FrozenInstanceError, astuple, dataclass, replace

from pydantic import BaseModel, ConfigDict, ValidationError


@dataclass(frozen=True)
class Contact:
    first_name: str
    last_name: str

    @property
    def display_name(self) -> str:
        parts = (self.first_name, self.last_name)
        return " ".join(parts)


alan = Contact("Alan", "Turing")

try:
    alan.first_name = "Allen"  # ty: ignore[invalid-assignment]
except FrozenInstanceError as err:
    print("Frozen:", err)

alan = replace(alan, first_name="Al")  # like `alan with { ... }`
first, last = astuple(alan)
print(first, last)  # Al Turing
print(alan.display_name)  # Al Turing

al = Contact("Al", "Turing")
print(al == alan)  # True (value equality)


# At the API boundary: Pydantic validates and can be frozen too
class ContactModel(BaseModel):
    model_config = ConfigDict(frozen=True)

    first_name: str
    last_name: str


ada = ContactModel(first_name="Ada", last_name="Lovelace")
print(ada.model_copy(update={"first_name": "Augusta"}))

try:
    ContactModel.model_validate({"first_name": "Ada", "last_name": 42})
except ValidationError as err:
    print(err.error_count(), "validation error")
