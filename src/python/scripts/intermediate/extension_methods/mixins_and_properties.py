# Demonstrates: when you own the class, add a method, a property, or a mixin
# Guide: docs/pages/intermediate/extension-methods.md#when-you-own-the-class
# Run:   uv run python src/python/scripts/intermediate/extension_methods/mixins_and_properties.py  # noqa: E501
from dataclasses import dataclass


class PrintMixin:
    """Adds `print_me()` to any class that has a `__str__`."""

    def print_me(self) -> None:
        print(self)


@dataclass(frozen=True)
class Person(PrintMixin):
    first_name: str
    last_name: str

    @property
    def display_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def __str__(self) -> str:
        return self.display_name


ada = Person("Ada", "Lovelace")
ada.print_me()  # "Ada Lovelace"
print(ada.display_name)  # "Ada Lovelace"
