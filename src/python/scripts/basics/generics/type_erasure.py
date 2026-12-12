# Demonstrates: generics are erased at runtime (no reified type parameters)
# Guide: docs/pages/basics/generics.md#what-happens-at-runtime
# Run:   uv run python src/python/scripts/basics/generics/type_erasure.py
from typing import get_args


class Box[T]:
    def __init__(self, value: T) -> None:
        self.value = value


int_box = Box(1)
str_box = Box("one")

# At runtime, both are just `Box`
print(type(int_box) is type(str_box))  # True
print(type(int_box))  # <class '__main__.Box'>

# The checker knows better than the runtime does
sneaky: Box[int] = Box(1)
sneaky.value = "oops"  # ty: ignore[invalid-assignment]
print(sneaky.value)  # oops (Python does not stop you)

# The alias remembers `int`, but the instances do not
print(get_args(Box[int]))  # (<class 'int'>,)
print(Box.__type_params__)  # (T,)

# In a list[int], the same is true
numbers: list[int] = [1, 2]
numbers.append("three")  # ty: ignore[invalid-argument-type]
print(numbers)  # [1, 2, 'three']
