# Demonstrates: ABC with abstract and overridable methods
# Guide: docs/pages/basics/classes.md#abstract-classes
# Run:   uv run python src/python/scripts/basics/classes/abstract_classes.py
from abc import ABC, abstractmethod
from typing import override


class MobileDevice(ABC):
    def call(self, recipient: int) -> None:
        print(f"Calling: {recipient}")

    @abstractmethod
    def power_on(self) -> None: ...

    def connect_cable(self) -> None:
        print("Connecting USB-C")


class AndroidPhone(MobileDevice):
    @override
    def power_on(self) -> None:
        print("Powering Android on")


class ApplePhone(MobileDevice):
    def __init__(self, version: int) -> None:
        self._version = version

    @override
    def power_on(self) -> None:
        print("Powering Apple on")

    @override
    def connect_cable(self) -> None:
        if self._version < 15:
            print("Connecting Lightning")
        else:
            print("Connecting USB-C")


pixel = AndroidPhone()
pixel.power_on()  # Powering Android on
pixel.connect_cable()  # Connecting USB-C

iphone = ApplePhone(14)
iphone.power_on()  # Powering Apple on
iphone.connect_cable()  # Connecting Lightning

try:
    MobileDevice()  # ty: ignore[abstract-class-instantiation]
except TypeError as err:
    print(err)  # Can't instantiate abstract class MobileDevice ...
