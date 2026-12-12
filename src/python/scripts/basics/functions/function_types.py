# Demonstrates: Callable (Func/Action), accepting and returning functions
# Guide: docs/pages/basics/functions.md#function-type
# Run:   uv run python src/python/scripts/basics/functions/function_types.py
from collections.abc import Callable


# Return a function: `Callable[[], None]` is `Action`
def make_logger() -> Callable[[], None]:
    def log() -> None:
        print("Here")

    return log


make_logger()()  # Here


# Accept a function: `Callable[[str], str]` is `Func<string, string>`
def apply(label: str, fx: Callable[[str], str]) -> str:
    return fx(label)


print(apply("Steve", lambda name: f"Hello, {name}"))  # Hello, Steve


# Generic higher-order function with a PEP 695 type parameter
def twice[T](fx: Callable[[T], T], value: T) -> T:
    return fx(fx(value))


def double(n: int) -> int:
    return n * 2


print(twice(double, 5))  # 20
