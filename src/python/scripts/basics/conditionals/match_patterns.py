# Demonstrates: Structural patterns with guards (tuple and class patterns)
# Guide: docs/pages/basics/conditionals.md#tuple-and-class-patterns
# Run:   uv run python src/python/scripts/basics/conditionals/match_patterns.py
from dataclasses import dataclass


def tier(acct: tuple[str, int]) -> str:
    match acct:
        case ("Diamond", n) if n >= 100_000:
            return "You are a VIP!"
        case ("Gold", n) if n >= 50_000:
            return "You are Gold!"
        case ("Silver", n) if n >= 10_000:
            return "You are Silver!"
        case _:
            return "You are regular."


print(tier(("Diamond", 100_000)))
print(tier(("Gold", 100)))


@dataclass
class Account:
    name: str
    balance: int


def describe(acct: Account) -> str:
    match acct:
        case Account(balance=b) if b >= 100_000:
            return f"{acct.name} is a VIP!"
        case Account(balance=b) if b >= 50_000:
            return f"{acct.name} is Gold!"
        case _:
            return f"{acct.name} is regular."


print(describe(Account("Gigi", 100_000)))
print(describe(Account("Didi Cheng", 5)))
