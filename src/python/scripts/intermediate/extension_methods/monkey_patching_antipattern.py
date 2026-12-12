# Demonstrates: why monkey-patching is an anti-pattern (and fails on builtins)
# Guide: docs/pages/intermediate/extension-methods.md#monkey-patching-dont
# Run:   uv run python src/python/scripts/intermediate/extension_methods/monkey_patching_antipattern.py  # noqa: E501
from dataclasses import dataclass


@dataclass
class Person:
    first_name: str
    last_name: str


def print_person(self: Person) -> None:
    print(f"{self.first_name} {self.last_name}")


# Works at runtime, but every type checker and IDE is now blind to it,
# and the patch is global for the whole process.
setattr(Person, "print", print_person)  # noqa: B010

ada = Person("Ada", "Lovelace")
getattr(ada, "print")()  # noqa: B009

# Builtins are protected on purpose.
try:
    setattr(str, "shout", lambda self: self.upper() + "!")  # noqa: B010
except TypeError as e:
    print(f"TypeError: {e}")
