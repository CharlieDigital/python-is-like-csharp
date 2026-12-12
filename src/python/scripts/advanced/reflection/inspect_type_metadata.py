# Demonstrates: inspecting a class (no instance needed) with get_type_hints
# Guide: docs/pages/advanced/reflection.md#inspecting-types-and-properties
# Run:   uv run python src/python/scripts/advanced/reflection/inspect_type_metadata.py

from dataclasses import dataclass, fields
from typing import get_type_hints


@dataclass
class Contact:
    first_name: str
    last_name: str
    age: int


ada = Contact("Ada", "Lovelace", 36)

# Inspect the class itself -- no instance needed
for name, hint in get_type_hints(Contact).items():
    print(f"{name} ({hint.__name__}) = {getattr(ada, name)}")

# first_name (str) = Ada
# last_name (str) = Lovelace
# age (int) = 36

# `dataclasses.fields` is the richer view of the same metadata
for field in fields(Contact):
    print(field.name, field.type)
