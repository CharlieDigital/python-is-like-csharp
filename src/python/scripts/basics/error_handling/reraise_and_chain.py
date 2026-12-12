# Demonstrates: Bare `raise` and exception chaining with `from`
# Guide: docs/pages/basics/error-handling.md#rethrowing
# Run:   uv run python src/python/scripts/basics/error_handling/reraise_and_chain.py


class ConfigError(Exception):
    pass


def parse(text: str) -> int:
    try:
        return int(text)
    except ValueError:
        print("Logging, then re-raising")
        raise  # Keeps the original traceback


def load_port(text: str) -> int:
    try:
        return parse(text)
    except ValueError as err:
        raise ConfigError(f"Bad port: {text}") from err


try:
    load_port("eighty")
except ConfigError as err:
    print(err)
    print(type(err.__cause__).__name__)
