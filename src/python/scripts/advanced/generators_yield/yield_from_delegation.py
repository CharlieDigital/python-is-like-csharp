# Demonstrates: sync generators, `yield from` delegation, and generator laziness
# Guide: docs/pages/advanced/generators-yield.md#yield-from
# Run:   uv run python src/python/scripts/advanced/generators_yield/yield_from_delegation.py  # noqa: E501

from collections.abc import Iterator


def gcal_events() -> Iterator[str]:
    print("  (calling Google Calendar)")
    yield "gcal-1"
    yield "gcal-2"


def o365_events() -> Iterator[str]:
    print("  (calling Office 365)")
    yield "o365-1"
    yield "o365-2"


def get_events() -> Iterator[str]:
    # `yield from` hands the loop over to another iterator
    yield from gcal_events()
    yield from o365_events()


events = get_events()  # Nothing has run yet; generators are lazy

print("Taking the first event only:")
print(next(events))

print("Taking the rest:")
for evt in events:
    print(evt)
