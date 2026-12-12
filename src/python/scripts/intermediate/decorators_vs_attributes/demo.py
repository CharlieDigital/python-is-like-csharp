# Demonstrates: typed decorators and module registration
# Guide: docs/pages/intermediate/decorators-vs-attributes.md#wrapping-a-function
# Run:   uv run python src/python/scripts/intermediate/decorators_vs_attributes/demo.py
from collections.abc import Callable
from functools import wraps


def traced[**P, R](fn: Callable[P, R]) -> Callable[P, R]:
    @wraps(fn)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print("Calling function")
        return fn(*args, **kwargs)

    return wrapper


@traced
def greet(name: str) -> str:
    return f"Hello, {name}"


registry: list[type] = []


def register[T: type](cls: T) -> T:
    registry.append(cls)
    return cls


@register
class AppModule:
    pass


if __name__ == "__main__":
    print(greet("Ada"))
    print(registry[0].__name__)
