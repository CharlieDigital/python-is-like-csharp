# Demonstrates: Python has no extension methods; use functions, Protocol, singledispatch
# Guide: docs/pages/intermediate/extension-methods.md#extension-members
# Run:   uv run python src/python/scripts/intermediate/extension_methods/extension_members.py  # noqa: E501
from dataclasses import dataclass
from functools import singledispatch
from typing import Protocol


@dataclass(frozen=True)
class Contact:
    first_name: str
    last_name: str


# 1. A plain function in your own module (the extension method equivalent)
def display_name(contact: Contact) -> str:
    return f"{contact.first_name} {contact.last_name}"


# 2. Same function, but typed against a Protocol so any "contact shaped"
#    object works (this is what `extension(IContact contact)` buys you in C#)
class Named(Protocol):
    @property
    def first_name(self) -> str: ...

    @property
    def last_name(self) -> str: ...


def display_name_of(contact: Named) -> str:
    return f"{contact.first_name} {contact.last_name}"


# 3. Dispatch on the type of the first argument (works for types you don't own)
@singledispatch
def describe(value: object) -> str:
    return f"something: {value}"


@describe.register
def _(value: int) -> str:
    return f"the number {value}"


@describe.register
def _(value: Contact) -> str:
    return f"the contact {display_name(value)}"


contact = Contact("Didi", "Cheng")
print(display_name(contact))
print(display_name_of(contact))
print(describe(42))
print(describe(contact))
print(describe(3.14))
