# Demonstrates: iterables, iterators, and a custom iterable class
# Guide: docs/pages/intermediate/iterators-enumerables.md#working-with-iterators-and-enumerables  # noqa: E501
# Run:   uv run python src/python/scripts/intermediate/iterators_enumerables/iterators_demo.py  # noqa: E501
from collections.abc import Iterable, Iterator

name_to_age = {"Anne": 12, "Bert": 23, "Carl": 43}

# Enumerate (the dict preserves insertion order, like OrderedDictionary)
for age in name_to_age.values():
    print(age)  # 12, 23, 43

# Convert to a list
ages = list(name_to_age.values())
print(ages)

# What `for` does under the hood (foreach is GetEnumerator/MoveNext/Current)
it = iter(name_to_age.values())
while True:
    try:
        value = next(it)
    except StopIteration:
        break
    print(f"next -> {value}")


# An iterable class the idiomatic way: `__iter__` is a generator
class Countdown:
    def __init__(self, start: int) -> None:
        self.start = start

    def __iter__(self) -> Iterator[int]:
        n = self.start
        while n > 0:
            yield n
            n -= 1


# The same thing written by hand: an iterable that hands out an iterator
class ManualCountdown:
    def __init__(self, start: int) -> None:
        self.start = start

    def __iter__(self) -> ManualCountdownIterator:
        return ManualCountdownIterator(self.start)


class ManualCountdownIterator:
    def __init__(self, current: int) -> None:
        self.current = current

    def __iter__(self) -> ManualCountdownIterator:
        return self  # an iterator is also an iterable

    def __next__(self) -> int:
        if self.current <= 0:
            raise StopIteration
        value = self.current
        self.current -= 1
        return value


def total(numbers: Iterable[int]) -> int:
    return sum(numbers)


for countdown in (Countdown(3), ManualCountdown(3)):
    print(list(countdown))  # [3, 2, 1]
    print(list(countdown))  # [3, 2, 1] (iterable: can enumerate again)
    print(total(countdown))  # 6

single_use = iter(Countdown(3))
print(next(single_use), next(single_use), next(single_use))  # 3 2 1
print(next(single_use, None))  # None (exhausted)
print(list(single_use))  # [] (an iterator is single-use)
