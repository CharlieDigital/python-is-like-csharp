# Demonstrates: Protocol (structural typing) as the Python answer to interfaces
# Guide: docs/pages/basics/classes.md#interfaces
# Run:   uv run python src/python/scripts/basics/classes/protocols.py
from typing import Protocol


class MobileDevice(Protocol):
    def call(self, recipient: int) -> None: ...


# Note: no base class and no `implements`
class AndroidPhone:
    def call(self, recipient: int) -> None:
        print(f"Android: {recipient}")


class ApplePhone:
    def call(self, recipient: int) -> None:
        print(f"Apple: {recipient}")


def dial(device: MobileDevice) -> None:
    device.call(1234567)


dial(AndroidPhone())  # Android: 1234567
dial(ApplePhone())  # Apple: 1234567
