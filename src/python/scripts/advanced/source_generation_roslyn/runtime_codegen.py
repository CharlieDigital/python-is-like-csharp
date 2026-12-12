# Demonstrates: runtime code generation in Python (and what the type checker can see)
# Guide: docs/pages/advanced/source-generation-roslyn.md#runtime-generation-in-python
# Run:   uv run python src/python/scripts/advanced/source_generation_roslyn/runtime_codegen.py  # noqa: E501

import inspect
from dataclasses import dataclass, make_dataclass


# 1. `@dataclass` writes __init__, __repr__, and __eq__ when the class is defined
@dataclass
class Product:
    sku: str
    price: float


print(inspect.signature(Product))  # (sku: str, price: float) -> None
print(Product("A-1", 9.5))  # Product(sku='A-1', price=9.5)


# 2. A generic base class gives you the "generated repository" without codegen
class Repository[T]:
    def __init__(self) -> None:
        self._items: dict[str, T] = {}

    def add(self, key: str, item: T) -> None:
        self._items[key] = item

    def get(self, key: str) -> T | None:
        return self._items.get(key)


class ProductRepository(Repository[Product]):
    pass


repository = ProductRepository()
repository.add("A-1", Product("A-1", 9.5))

print(repository.get("A-1"))  # `ty` knows this is `Product | None`


# 3. Types built at runtime work, but the type checker cannot see them
Order = make_dataclass("Order", [("id", int), ("total", float)])
order = Order(1, 42.0)

print(order)  # Order(id=1, total=42.0)
