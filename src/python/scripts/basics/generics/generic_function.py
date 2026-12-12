# Demonstrates: generic functions and constrained type parameters
# Guide: docs/pages/basics/generics.md#generic-functions
# Run:   uv run python src/python/scripts/basics/generics/generic_function.py
from collections.abc import Sequence


class MobileDevice:
    def reboot(self) -> None:
        print("Rebooting the device...")


class AndroidPhone(MobileDevice):
    pass


class Fixer:
    def fix[TDevice: MobileDevice](self, device: TDevice) -> TDevice:
        device.reboot()
        return device


pixel = AndroidPhone()
fixer = Fixer()
fixed = fixer.fix(pixel)  # Rebooting the device...
print(type(fixed).__name__)  # AndroidPhone (not just MobileDevice)


def first[T](items: Sequence[T]) -> T:
    return items[0]


print(first(["Ada", "Alan"]))  # Ada
print(first([1, 2, 3]) + 1)  # 2 (ty knows it is an int)


# A constraint (not a bound) restricts T to an exact set of types
def add[T: (int, str)](a: T, b: T) -> T:
    return a + b


print(add(1, 2), add("a", "b"))  # 3 ab
