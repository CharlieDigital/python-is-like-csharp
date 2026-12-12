# Demonstrates: nested tuples as plain aliases, then as NamedTuples
# Guide: docs/pages/intermediate/tuples.md#tuples-tuples-and-more-tuples
# Run:   uv run python src/python/scripts/intermediate/tuples/nested_tuple_alias.py
from enum import StrEnum
from typing import NamedTuple


class Platform(StrEnum):
    MASTODON = "Mastodon"
    BLUESKY = "Bluesky"
    THREADS = "Threads"


# Plain tuples: aliases can refer to other aliases (C# cannot do this)
type Social = tuple[str, Platform]
type Profile = tuple[str, list[Social]]


def get_plain_profiles() -> list[Profile]:
    return [
        (
            "Charles",
            [
                ("@chrlschn", Platform.MASTODON),
                ("@chrlschn", Platform.BLUESKY),
            ],
        ),
        ("Sandra", [("@sndrchn", Platform.THREADS)]),
    ]


plain = get_plain_profiles()
print(plain[0][0])  # "Charles"
print(plain[0][1][0][0])  # "@chrlschn"  (what does [1][0][0] even mean?)

# Nested unpacking reads better than indexes
for name, socials in plain:
    for handle, platform in socials:
        print(f"{name}: {handle} on {platform}")


# NamedTuples: the same shape with named access, like the C# aliased tuple
class NamedSocial(NamedTuple):
    handle: str
    platform: Platform


class NamedProfile(NamedTuple):
    name: str
    socials: list[NamedSocial]


def get_profiles() -> list[NamedProfile]:
    charles = [
        NamedSocial("@chrlschn", Platform.MASTODON),
        NamedSocial("@chrlschn", Platform.BLUESKY),
    ]
    sandra = [NamedSocial("@sndrchn", Platform.THREADS)]
    return [NamedProfile("Charles", charles), NamedProfile("Sandra", sandra)]


profiles = get_profiles()
print(profiles[0].name)  # "Charles"
print(profiles[0].socials[0].handle)  # "@chrlschn"
print(profiles[1].name)  # "Sandra"
print(profiles[1].socials[0].handle)  # "@sndrchn"
