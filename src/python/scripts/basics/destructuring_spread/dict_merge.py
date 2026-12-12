# Demonstrates: dict merge with | and ** (the nearest thing to object spread)
# Guide: docs/pages/basics/destructuring-spread.md#objects
# Run:   uv run python src/python/scripts/basics/destructuring_spread/dict_merge.py
ada = {"first_name": "Ada", "last_name": "Lovelace"}

charles = {
    "first_name": "Charles",
    "last_name": "Babbage",
    "nick_name": "Chuck",
}

ada_clone = {**ada}
print(ada_clone)  # {'first_name': 'Ada', 'last_name': 'Lovelace'}

# Later keys win, exactly like JS spread
who = {**ada, **charles}
print(who)  # {'first_name': 'Charles', 'last_name': 'Babbage', 'nick_name': 'Chuck'}

# ✅ The idiomatic spelling since 3.9
who = ada | charles
print(who == {**ada, **charles})  # True

# `|=` updates in place
ada |= {"nick_name": "Countess"}
print(ada)


# ** also spreads a dict into keyword arguments
def greet(first_name: str, last_name: str, nick_name: str | None = None) -> str:
    return f"Hello, {nick_name or first_name} {last_name}"


print(greet(**charles))  # Hello, Chuck Babbage
