# Demonstrates: a generic class with a bound type parameter (PEP 695)
# Guide: docs/pages/basics/generics.md#generic-classes
# Run:   uv run python src/python/scripts/basics/generics/generic_class.py


class MobileDevice:
    def reboot(self) -> None:
        print("Rebooting the device...")


class AndroidPhone(MobileDevice):
    pass


class ApplePhone(MobileDevice):
    pass


pixel = AndroidPhone()
iphone = ApplePhone()


# 👇 `TDevice: MobileDevice` is the bound (`where TDevice : MobileDevice`)
class Fixer[TDevice: MobileDevice]:
    def __init__(self, device: TDevice) -> None:
        self._device = device

    def fix(self) -> None:
        self._device.reboot()


fixer = Fixer(pixel)  # Inferred as Fixer[AndroidPhone]
fixer.fix()  # Rebooting the device...

# Fixer("not a device")  # ❌ ty: str is not a MobileDevice


# A plain unbounded generic
class Box[T]:
    def __init__(self, value: T) -> None:
        self.value = value


box = Box(iphone)
print(type(box.value).__name__)  # ApplePhone
