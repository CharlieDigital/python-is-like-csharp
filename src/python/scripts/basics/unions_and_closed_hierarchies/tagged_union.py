# Demonstrates: the TypeScript-style tagged union, and why Python rarely needs the tag
# Guide: docs/pages/basics/unions-and-closed-hierarchies.md#the-typescript-starting-point
# Run:   uv run python src/python/scripts/basics/unions_and_closed_hierarchies/tagged_union.py
# ruff: noqa: E501
from typing import Literal, TypedDict, assert_never


class Scooter(TypedDict):
    kind: Literal["scooter"]
    electric: bool


class Car(TypedDict):
    kind: Literal["car"]
    seats: int


class Train(TypedDict):
    kind: Literal["train"]
    type: Literal["bullet", "normal"]


type TransitOption = Scooter | Car | Train


def describe(transit: TransitOption) -> str:
    match transit["kind"]:
        case "scooter":
            return "Scooter"
        case "car":
            return "Car"
        case "train":
            return "Train"
        case unreachable:
            # 👇 Compile-time trick, AND it raises at runtime
            assert_never(unreachable)


print(describe({"kind": "car", "seats": 5}))  # Car

try:
    # A bad value that sails past a type-erased check in TS
    describe({"kind": "plane"})  # type: ignore[arg-type]  # ty: ignore[invalid-argument-type]
except AssertionError as err:
    print("AssertionError:", err)
