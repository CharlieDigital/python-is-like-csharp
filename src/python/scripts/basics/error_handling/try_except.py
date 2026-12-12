# Demonstrates: raise, try/except/else/finally
# Guide: docs/pages/basics/error-handling.md#try-except-finally
# Run:   uv run python src/python/scripts/basics/error_handling/try_except.py


def risky(flag: bool) -> str:
    if flag:
        raise ValueError("Oops!")
    return "fine"


try:
    risky(True)
except ValueError as err:
    print("Handled:", err)
finally:
    print("Always executed")

try:
    result = risky(False)
except Exception:
    print("Not reached")
else:
    print("Only on success:", result)
finally:
    print("Always executed")
