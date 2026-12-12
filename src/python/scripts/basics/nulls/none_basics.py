# Demonstrates: None, narrowing, and the lack of `?.`
# Guide: docs/pages/basics/nulls.md#nullability
# Run:   uv run python src/python/scripts/basics/nulls/none_basics.py
from dataclasses import dataclass


@dataclass
class User:
    id: int
    first_name: str | None = None


def find_user(name: str, email: str | None) -> User | None:
    if email is None or not email.strip():
        return None  # No email: nothing to look up
    return User(id=1, first_name=name)


def handle_of(email: str | None) -> str | None:
    # No `?.` operator; spell the check out
    return email.split("@")[0] if email else None


print(find_user("Ada", None))
print(find_user("Ada", "ada@example.com"))
print(handle_of("ada@example.com"), handle_of(None))

x: str | None = None
print(x is None)
