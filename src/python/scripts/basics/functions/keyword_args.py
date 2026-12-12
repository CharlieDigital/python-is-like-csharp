# Demonstrates: named arguments, keyword-only (*) and positional-only (/) params
# Guide: docs/pages/basics/functions.md#passing-named-parameters
# Run:   uv run python src/python/scripts/basics/functions/keyword_args.py


def hello(first_name: str, last_name: str) -> None:
    print(f"Hello, {first_name} {last_name}")


# Any parameter can be passed by name, in any order
hello(last_name="Lee", first_name="Amy")


# Everything after `*` MUST be passed by name
def connect(host: str, *, port: int = 5432, timeout: float = 5.0) -> str:
    return f"{host}:{port} (timeout={timeout})"


print(connect("localhost", port=6543))
# connect("localhost", 6543)  # TypeError: takes 1 positional argument


# Everything before `/` MUST be passed by position
def clamp(value: int, /, low: int = 0, high: int = 10) -> int:
    return max(low, min(value, high))


print(clamp(42, high=20))  # 20
