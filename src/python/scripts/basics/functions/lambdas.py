# Demonstrates: lambda expressions and why a nested def wins past one expression
# Guide: docs/pages/basics/functions.md#lambda-expressions
# Run:   uv run python src/python/scripts/basics/functions/lambdas.py
from collections.abc import Callable


def shout(msg: str) -> None:
    print(msg.upper())


contacts = ["Allie", "Stella", "Carson"]

# The closest thing to `contacts.ForEach(fn)` is a plain loop
for contact in contacts:
    shout(contact)

# A lambda holds exactly ONE expression: no statements, no `return`
by_length = sorted(contacts, key=lambda name: len(name))
print(by_length)  # ['Allie', 'Stella', 'Carson']

# ✅ When the function already has the right shape, pass it directly
print(sorted(contacts, key=len))


# Need a statement? Use a nested `def` instead of cramming a lambda
def make_normalizer(prefix: str) -> Callable[[str], str]:
    def normalize(name: str) -> str:
        cleaned = name.strip().upper()
        return f"{prefix}{cleaned}"

    return normalize


normalize = make_normalizer("contact:")
print(normalize("  ada lovelace "))  # contact:ADA LOVELACE


# Closures read captured variables freely; `nonlocal` is needed to rebind
def make_counter() -> Callable[[], int]:
    count = 0

    def increment() -> int:
        nonlocal count
        count += 1
        return count

    return increment


counter = make_counter()
print(counter(), counter())  # 1 2
