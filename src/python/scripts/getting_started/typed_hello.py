# Demonstrates: A typed function that `ty` and `ruff` both accept
# Guide: docs/pages/getting-started.md#type-check-and-lint
# Run:   uv run python src/python/scripts/getting_started/typed_hello.py


def greet(name: str, times: int = 1) -> str:
    return ", ".join([f"Hello, {name}"] * times)


print(greet("Ada Lovelace", times=2))
