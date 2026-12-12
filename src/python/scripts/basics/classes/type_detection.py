# Demonstrates: isinstance and match class patterns vs `is` patterns
# Guide: docs/pages/basics/classes.md#class-detection
# Run:   uv run python src/python/scripts/basics/classes/type_detection.py


class MobileDevice:
    pass


class AndroidPhone(MobileDevice):
    pass


class ApplePhone(MobileDevice):
    def __init__(self, version: int) -> None:
        self.version = version


pixel = AndroidPhone()
iphone16 = ApplePhone(16)
iphone14 = ApplePhone(14)

print(isinstance(pixel, AndroidPhone))  # True
print(isinstance(pixel, MobileDevice))  # True


def check_device(device: MobileDevice) -> str:
    match device:
        case AndroidPhone():
            return "This is an Android phone"
        case ApplePhone(version=v) if v >= 15:
            return "This is an Apple phone with USB-C"
        case ApplePhone():
            return "This is an Apple phone with Lightning"
        case _:
            return "Mobile device"


print(check_device(pixel))  # This is an Android phone
print(check_device(iphone16))  # This is an Apple phone with USB-C
print(check_device(iphone14))  # This is an Apple phone with Lightning
