# Demonstrates: packages, relative imports, __all__, and TYPE_CHECKING for cycles
# Guide: docs/pages/basics/import-vs-using.md#multi-file
# Run:   uv run python src/python/scripts/basics/import_vs_using/package_layout.py
import importlib
import sys
import tempfile
from pathlib import Path
from textwrap import dedent

# Modules that use relative imports cannot be run directly (`python address.py`
# fails), so this script writes a tiny package to a temp dir and imports it.
FILES = {
    "crm/__init__.py": """
        from .address import Address
        from .contact import Contact

        __all__ = ["Address", "Contact"]
    """,
    "crm/address.py": """
        from dataclasses import dataclass
        from typing import TYPE_CHECKING

        if TYPE_CHECKING:  # Only the type checker sees this import
            from .contact import Contact


        @dataclass
        class Address:
            city: str
            resident: "Contact | None" = None
    """,
    "crm/contact.py": """
        from dataclasses import dataclass

        from .address import Address


        @dataclass
        class Contact:
            name: str
            address: Address
    """,
    "crm/helpers.py": """
        __all__ = ["public_helper"]


        def public_helper() -> str:
            return "public"


        def other_helper() -> str:
            return "not exported by *"
    """,
}


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        for name, source in FILES.items():
            path = Path(tmp, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(dedent(source).lstrip())

        sys.path.insert(0, tmp)
        crm = importlib.import_module("crm")

        # `__init__.py` re-exports: `from crm import Contact` just works
        address = crm.Address("London")
        contact = crm.Contact("Ada Lovelace", address)
        address.resident = contact
        print(contact.name, "lives in", contact.address.city)

        # `from module import *` only grabs names listed in `__all__`
        scope: dict[str, object] = {}
        exec("from crm.helpers import *", scope)
        print(sorted(k for k in scope if not k.startswith("__")))  # ['public_helper']

        print(crm.__all__)  # ['Address', 'Contact']


main()
