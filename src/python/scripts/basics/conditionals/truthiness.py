# Demonstrates: Equality and truthiness gotchas
# Guide: docs/pages/basics/conditionals.md#equality-and-truthiness
# Run:   uv run python src/python/scripts/basics/conditionals/truthiness.py

# No JS-style coercion in ==, with two numeric exceptions
print(5 == "5")  # False
print(1 == 1.0)  # True
print(True == 1)  # True: bool is an int

# Truthiness: any object can sit in an `if`
for value in [None, False, 0, 0.0, "", [], {}, set(), "0", [0], " "]:
    print(f"{value!r:>6} -> {bool(value)}")


# Gotcha: `not email` merges None and ""
def check(email: str | None) -> None:
    if not email:
        print("None or empty: cannot tell which")
    if email is None:
        print("Only None")
    if email == "":
        print("Only empty")


check("")
check(None)
