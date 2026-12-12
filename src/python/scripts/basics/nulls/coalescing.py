# Demonstrates: No `??` operator; `or` coalesces falsy values, not just None
# Guide: docs/pages/basics/nulls.md#null-coalescing
# Run:   uv run python src/python/scripts/basics/nulls/coalescing.py


def handle_of(email: str | None, user_id: str) -> str:
    return email.split("@")[0] if email else user_id


print(handle_of("ada@example.com", "u1"))
print(handle_of(None, "u1"))

# Gotcha: `or` treats 0 and "" as missing
retries: int | None = 0
print(retries or 3)  # 3 (not what you meant)
print(3 if retries is None else retries)  # 0

# The `??=` equivalent
handle: str | None = None
if handle is None:
    handle = "unknown"
print(handle)

# dict.get() returns None for missing keys
ages = {"Anne": 12}
print(ages.get("Zed"), ages.get("Zed", 0))
