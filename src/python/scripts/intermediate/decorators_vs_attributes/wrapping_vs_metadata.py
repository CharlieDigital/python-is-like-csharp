# Demonstrates: decorators wrap and replace callables; attributes only add metadata
# Guide: docs/pages/intermediate/decorators-vs-attributes.md#active-vs-passive
# Run:   uv run python src/python/scripts/intermediate/decorators_vs_attributes/wrapping_vs_metadata.py  # noqa: E501
import functools
import time
from collections.abc import Callable


# 1. An "active" decorator: replaces the function with a wrapper
def timed[**P, R](fn: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(fn)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            elapsed = (time.perf_counter() - start) * 1000
            name = getattr(fn, "__name__", "fn")
            print(f"{name} took {elapsed:.2f}ms")

    return wrapper


@timed
def add(a: int, b: int) -> int:
    return a + b


print(add(1, 2))  # prints the timing, then 3
print(add.__name__)  # "add" thanks to functools.wraps


# 2. A decorator with arguments (a decorator factory)
def retry[**P, R](times: int) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorate(fn: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(fn)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(1, times):
                try:
                    return fn(*args, **kwargs)
                except ValueError:
                    print(f"attempt {attempt} failed")
            return fn(*args, **kwargs)

        return wrapper

    return decorate


calls = 0


@retry(times=3)
def flaky() -> str:
    global calls
    calls += 1
    if calls < 3:
        raise ValueError("not yet")
    return "ok"


print(flaky())


# 3. The "attribute-like" use: a decorator that only attaches metadata
#    (you must write the code that reads it, just like reflection in C#)
def route[F: Callable[..., object]](path: str) -> Callable[[F], F]:
    def decorate(fn: F) -> F:
        fn.__route__ = path  # ty: ignore[missing-attribute]
        return fn

    return decorate


@route("/health")
def health() -> str:
    return "ok"


print(getattr(health, "__route__", None))  # "/health"
