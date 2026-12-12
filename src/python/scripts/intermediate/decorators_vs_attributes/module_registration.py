# Demonstrates: a decorator runs code at definition time and registers classes
# Guide: docs/pages/intermediate/decorators-vs-attributes.md#example-module-registration
# Run:   uv run python src/python/scripts/intermediate/decorators_vs_attributes/module_registration.py  # noqa: E501
from typing import Protocol


class Module(Protocol):
    def init(self) -> None: ...


# A registry
module_registry: list[type[Module]] = []


# A decorator is a function that receives the class and runs *right now*
def module_initializer[T: Module](cls: type[T]) -> type[T]:
    module_registry.append(cls)
    return cls


@module_initializer  # Register this module for initialization
class AppModule:
    def init(self) -> None:
        print("Initialized the app module")


# This one isn't registered
class OtherModule:
    def init(self) -> None:
        print("Initialized the other module")


for module_type in module_registry:
    module_type().init()

# "Initialized the app module"
