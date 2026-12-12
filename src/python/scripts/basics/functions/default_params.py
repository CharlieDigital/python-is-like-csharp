# Demonstrates: default parameter values and the mutable default argument trap
# Guide: docs/pages/basics/functions.md#default-parameter-values
# Run:   uv run python src/python/scripts/basics/functions/default_params.py


def hello(name: str = "(no name)") -> None:
    print(f"Hello, {name}")


hello()  # Hello, (no name)
hello("Carl")  # Hello, Carl


# ❌ The default list is created ONCE, when `def` runs
def add_bad(name: str, items: list[str] = []) -> list[str]:  # noqa: B006
    items.append(name)
    return items


print(add_bad("Tomi"))  # ['Tomi']
print(add_bad("Rascal"))  # ['Tomi', 'Rascal']  (surprise!)


# ✅ Use `None` as the sentinel and build the list per call
def add_good(name: str, items: list[str] | None = None) -> list[str]:
    if items is None:
        items = []
    items.append(name)
    return items


print(add_good("Tomi"))  # ['Tomi']
print(add_good("Rascal"))  # ['Rascal']
