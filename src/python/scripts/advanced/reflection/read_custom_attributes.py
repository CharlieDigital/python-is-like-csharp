# Demonstrates: Annotated metadata as the Python analogue of a custom attribute
# Guide: docs/pages/advanced/reflection.md#reading-custom-attributes
# Run:   uv run python src/python/scripts/advanced/reflection/read_custom_attributes.py

from dataclasses import dataclass
from typing import Annotated, get_type_hints


class Sensitive:
    """Marker: the field must not appear in logs."""


@dataclass
class Driver:
    name: str
    license_number: Annotated[str, Sensitive()]
    vehicle: str


driver = Driver("Charles", "DL-12345", "Minivan")

# `include_extras=True` keeps the `Annotated` metadata
hints = get_type_hints(Driver, include_extras=True)

for name, hint in hints.items():
    metadata = getattr(hint, "__metadata__", ())
    hidden = any(isinstance(m, Sensitive) for m in metadata)
    value = getattr(driver, name)
    if hidden:
        value = "[REDACTED]"
    print(f"{name}: {value}")

# name: Charles
# license_number: [REDACTED]
# vehicle: Minivan
