# Demonstrates: Docstrings are inherited at runtime (C# `<inheritdoc />`)
# Guide: docs/pages/basics/comments.md#inheriting-docs
# Run:   uv run python src/python/scripts/basics/comments/inherited_docs.py
import inspect


class MobileDevice:
    def call(self, recipient: int) -> str:
        """Call a phone number."""
        return f"Calling: {recipient}"


class AndroidPhone(MobileDevice):
    def call(self, recipient: int) -> str:
        return super().call(recipient)


print(AndroidPhone.call.__doc__)  # None: not copied
print(inspect.getdoc(AndroidPhone.call))  # Inherited
print(AndroidPhone().call(1234567))
