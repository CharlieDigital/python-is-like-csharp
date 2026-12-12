# Demonstrates: EAFP (idiomatic Python) vs LBYL (idiomatic C#)
# Guide: docs/pages/basics/error-handling.md#eafp-vs-lbyl
# Run:   uv run python src/python/scripts/basics/error_handling/eafp_vs_lbyl.py
from contextlib import suppress

data = {"age": "42"}
bad = {"age": "forty-two"}


# LBYL: look before you leap (C# `int.TryParse` style)
def age_lbyl(row: dict[str, str]) -> int | None:
    if "age" in row and row["age"].isdigit():
        return int(row["age"])
    return None


# EAFP: easier to ask forgiveness than permission
def age_eafp(row: dict[str, str]) -> int | None:
    try:
        return int(row["age"])
    except (KeyError, ValueError):
        return None


print(age_lbyl(data), age_lbyl(bad))
print(age_eafp(data), age_eafp(bad))

# `with` is the analogue of C# `using`
with suppress(KeyError):
    data["missing"]

with open(__file__, encoding="utf-8") as handle:
    print(handle.readline().strip())
