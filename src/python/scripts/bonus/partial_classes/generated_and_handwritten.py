# Demonstrates: extending generated code by subclassing instead of `partial`
# Guide: docs/pages/bonus/partial-classes.md#source-generation
# Run:   uv run python src/python/scripts/bonus/partial_classes/generated_and_handwritten.py  # noqa: E501

from dataclasses import dataclass


@dataclass
class Order:
    id: int
    shipped: bool = False


# Imagine that this file is generated and you must never edit it
class OrderRepositoryBase[T]:
    def __init__(self) -> None:
        self.items: dict[int, T] = {}

    def add(self, id: int, entity: T) -> None:
        self.items[id] = entity

    def update(self, id: int, entity: T) -> None:
        self.items[id] = entity


# Your file: the extra methods live in a subclass
class OrderRepository(OrderRepositoryBase[Order]):
    def update_if_not_shipped(self, order: Order) -> None:
        if not self.items[order.id].shipped:
            self.update(order.id, order)
            print("Order -> update_if_not_shipped")


repository = OrderRepository()
repository.add(1, Order(1))
repository.update_if_not_shipped(Order(1, shipped=True))
