# Demonstrates: discovering implementations with __subclasses__ and a decorator registry
# Guide: docs/pages/advanced/reflection.md#assembly-scanning-and-type-discovery
# Run:   uv run python src/python/scripts/advanced/reflection/subclass_module_discovery.py  # noqa: E501

from typing import ClassVar


class Module:
    initialize_on_startup: ClassVar[bool] = False

    def init(self) -> None:
        raise NotImplementedError


def module_initializer[T: type[Module]](cls: T) -> T:
    cls.initialize_on_startup = True
    return cls


@module_initializer
class AppModule(Module):
    def init(self) -> None:
        print("Initialized the app module")


class OtherModule(Module):
    def init(self) -> None:
        print("Initialized the other module")


# Only classes whose module has been imported show up here
for module_type in Module.__subclasses__():
    if module_type.initialize_on_startup:
        module_type().init()
# "Initialized the app module"
