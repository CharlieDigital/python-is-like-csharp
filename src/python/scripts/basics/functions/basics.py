# Demonstrates: required, default, and optional parameters plus local functions
# Guide: docs/pages/basics/functions.md#basics
# Run:   uv run python src/python/scripts/basics/functions/basics.py
from collections.abc import Callable


def fn(
    name: str,  # Required parameter
    notify: Callable[[], None],  # Function parameter
    affiliation: str = "unaffiliated",  # Default parameter
    nick_name: str | None = None,  # Optional parameter
) -> None:
    x = "1"
    y = "2"

    # Local function (a lambda works too, but ruff prefers `def`)
    def fx() -> None:
        print(f"x = {x}")

    def fy() -> None:
        print(f"y = {y}")

    fx()  # x = 1
    fy()  # y = 2
    notify()
    print(name, affiliation, nick_name)


fn("Ada Lovelace", lambda: print("Notified"))
fn("Alan Turing", lambda: None, affiliation="Bletchley", nick_name="Prof")
