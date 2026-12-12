# Demonstrates: calling and checking methods by name with getattr and inspect
# Guide: docs/pages/advanced/reflection.md#invoking-methods-dynamically
# Run:   uv run python src/python/scripts/advanced/reflection/invoke_method_dynamically.py  # noqa: E501

import inspect


class Greeter:
    def greet(self, name: str) -> str:
        return f"Hello, {name}!"


greeter = Greeter()
method_name = "greet"  # Imagine this came from config or a request

method = getattr(greeter, method_name)  # `Any`: the type checker gives up here

print(method("Ada"))  # Hello, Ada!

# Python checks the arguments at call time, not before
print(inspect.signature(Greeter.greet))  # (self, name: str) -> str

try:
    method("Ada", "Turing")
except TypeError as ex:
    print(ex)  # Greeter.greet() takes 2 positional arguments but 3 were given

# `setattr` is the write side
attribute_name = "nickname"
setattr(greeter, attribute_name, "Countess")

print(greeter.__dict__)  # {'nickname': 'Countess'}
