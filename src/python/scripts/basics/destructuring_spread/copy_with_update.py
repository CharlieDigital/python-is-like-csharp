# Demonstrates: dataclasses.replace and model_copy as the `with` expression
# Guide: docs/pages/basics/destructuring-spread.md#copy-with-changes
# Run:   uv run python src/python/scripts/basics/destructuring_spread/copy_with_update.py
# ruff: noqa: E501
from dataclasses import dataclass, replace

from pydantic import BaseModel, ConfigDict


@dataclass(frozen=True)
class Person:
    first_name: str
    last_name: str
    nick_name: str | None = None


ada = Person("Ada", "Lovelace")
charles = Person("Charles", "Babbage", "Chuck")

ada_clone = replace(ada)
print(ada_clone)  # Person(first_name='Ada', last_name='Lovelace', nick_name=None)
print(ada_clone == ada, ada_clone is ada)  # True False

who = replace(ada, nick_name=charles.nick_name)
print(who)  # Person(first_name='Ada', last_name='Lovelace', nick_name='Chuck')


class Contact(BaseModel):
    model_config = ConfigDict(frozen=True)

    first_name: str
    last_name: str
    nick_name: str | None = None


contact = Contact(first_name="Ada", last_name="Lovelace")

# Note: `update` is NOT re-validated, so prefer a full round trip for untrusted data
updated = contact.model_copy(update={"nick_name": "Countess"})
print(updated)

revalidated = Contact.model_validate({**contact.model_dump(), "nick_name": "Countess"})
print(revalidated == updated)  # True
