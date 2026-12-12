# Demonstrates: ruff-formatted, ty-clean Python to compare with CSharpier
# Guide: docs/pages/how-to/code-formatting.md#sample-output
# Run:   uv run python src/python/scripts/how_to/code_formatting/person.py  # noqa: E501


class Person:
    def __init__(self, first_name: str, last_name: str) -> None:
        self.first_name = first_name
        self.last_name = last_name

    @property
    def display_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def contact(self) -> None:
        print("Contacting...")


person = Person("Ada", "Lovelace")

print(person.display_name)
person.contact()

# `ty check` rejects this line, so it stays a comment:
# person.contact(42)
