# Demonstrates: Custom exception types and filtering by type
# Guide: docs/pages/basics/error-handling.md#exception-types
# Run:   uv run python src/python/scripts/basics/error_handling/custom_exceptions.py


class NotFoundError(Exception):
    def __init__(self, resource: str) -> None:
        super().__init__(f"{resource} not found")
        self.resource = resource


def load(name: str) -> str:
    if name != "Ada Lovelace":
        raise NotFoundError(name)
    return name


for name in ["Ada Lovelace", "Alan Turing"]:
    try:
        print(load(name))
    except NotFoundError as err:
        print("Handle NotFoundError:", err.resource)
    except Exception:
        print("Handle all other errors")
    finally:
        print("Always executed")
