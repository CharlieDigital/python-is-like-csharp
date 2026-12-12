# Demonstrates: class inheritance
# Guide: docs/pages/basics/classes.md#inheriting-classes
# Run:   uv run python src/python/scripts/basics/classes/inheritance.py


class MobileDevice:
    def call(self, recipient: int) -> None:
        print(f"Calling: {recipient}")


class AndroidPhone(MobileDevice):
    pass


class ApplePhone(MobileDevice):
    pass


pixel = AndroidPhone()
pixel.call(1234567)  # Calling: 1234567

iphone = ApplePhone()
iphone.call(1234567)  # Calling: 1234567
