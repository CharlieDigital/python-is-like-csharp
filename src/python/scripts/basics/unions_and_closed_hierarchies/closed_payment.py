# Demonstrates: a closed-style hierarchy with a shared base, @final leaves, and match
# Guide: docs/pages/basics/unions-and-closed-hierarchies.md#closed-hierarchies-closed
# Run:   uv run python src/python/scripts/basics/unions_and_closed_hierarchies/closed_payment.py
# ruff: noqa: E501
from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from typing import assert_never, final


@dataclass(frozen=True)
class Payment:
    amount: Decimal  # 👈 Declared once; every case gets it


@final
@dataclass(frozen=True)
class CardPayment(Payment):
    last4: str


@final
@dataclass(frozen=True)
class BankTransfer(Payment):
    iban: str


# Python can't seal the base, so we list the cases ourselves
type AnyPayment = CardPayment | BankTransfer


def fee(payment: AnyPayment) -> Decimal:
    match payment:
        case CardPayment(amount=amount):
            return amount * Decimal("0.029")
        case BankTransfer():
            return Decimal("0.50")
        case _:
            assert_never(payment)


payments: list[AnyPayment] = [
    CardPayment(Decimal("100"), "4242"),
    BankTransfer(Decimal("250"), "DE89370400440532013000"),
]

for payment in payments:
    print(f"{type(payment).__name__}: {payment.amount} -> fee {fee(payment)}")
# CardPayment: 100 -> fee 2.900
# BankTransfer: 250 -> fee 0.50


# ✅ Idiomatic Python: put the behavior ON the subclasses
class Charge(ABC):
    def __init__(self, amount: Decimal) -> None:
        self.amount = amount

    @abstractmethod
    def fee(self) -> Decimal: ...


class CardCharge(Charge):
    def fee(self) -> Decimal:
        return self.amount * Decimal("0.029")


class BankCharge(Charge):
    def fee(self) -> Decimal:
        return Decimal("0.50")


print([c.fee() for c in (CardCharge(Decimal("100")), BankCharge(Decimal("250")))])
