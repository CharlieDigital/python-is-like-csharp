# Demonstrates: a basic class with __init__, a property, and the dataclass shortcut
# Guide: docs/pages/basics/classes.md#basic-classes
# Run:   uv run python src/python/scripts/basics/classes/basic_class.py
from dataclasses import dataclass


class Person:
    def __init__(self, first_name: str, last_name: str) -> None:
        self._first = first_name
        self._last = last_name

    @property
    def display_name(self) -> str:
        return f"{self._first} {self._last}"

    def notify(self) -> None:
        cls = type(self).__name__
        print(f"Notified {cls}: {self.display_name}")


frankie = Person("Frank", "Sinatra")
frankie.notify()  # Notified Person: Frank Sinatra


# Idiomatic: @dataclass writes __init__, __repr__, and __eq__ for us.
# It is the closest thing Python has to a C# primary constructor.
@dataclass
class Contact:
    first_name: str
    last_name: str

    @property
    def display_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def notify(self) -> None:
        print(f"Notified {type(self).__name__}: {self.display_name}")


Contact("Frank", "Sinatra").notify()  # Notified Contact: Frank Sinatra
print(Contact("Ada", "Lovelace"))  # Contact(first_name='Ada', last_name='Lovelace')
