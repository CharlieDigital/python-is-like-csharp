# Demonstrates: fanning concurrent producers into one typed stream of union values
# Guide: docs/pages/advanced/channels.md#pairing-channels-with-unions
# Run:   uv run python src/python/scripts/advanced/channels/union_channel_fan_in.py  # noqa: E501

import math
from collections import defaultdict
from dataclasses import dataclass
from typing import assert_never

import anyio
from anyio.streams.memory import MemoryObjectReceiveStream, MemoryObjectSendStream


@dataclass(frozen=True)
class Urgency:
    level: str


@dataclass(frozen=True)
class Routing:
    team: str


@dataclass(frozen=True)
class Keywords:
    tags: list[str]


type CallLogFacet = Urgency | Routing | Keywords
type FacetMessage = tuple[int, CallLogFacet]


def summarize(facet: CallLogFacet) -> str:
    match facet:
        case Urgency(level=level):
            return f"urgency={level}"
        case Routing(team=team):
            return f"team={team}"
        case Keywords(tags=tags):
            return f"tags={len(tags)}"
        case _ as unreachable:
            assert_never(unreachable)  # Add a facet and `ty` flags this line


async def produce(
    sender: MemoryObjectSendStream[FacetMessage],
    call_id: int,
    facet: CallLogFacet,
    delay: float,
) -> None:
    await anyio.sleep(delay)  # Stand-in for an API or LLM call
    await sender.send((call_id, facet))


# Single reader aggregates results safely without locks
async def consume(receiver: MemoryObjectReceiveStream[FacetMessage]) -> None:
    results: defaultdict[int, list[str]] = defaultdict(list)

    async with receiver:
        async for call_id, facet in receiver:
            results[call_id].append(summarize(facet))

    for call_id, facets in sorted(results.items()):
        print(f"Call #{call_id}: {' | '.join(facets)}")


async def main() -> None:
    send, receive = anyio.create_memory_object_stream[FacetMessage](math.inf)

    async with anyio.create_task_group() as group:
        group.start_soon(consume, receive)  # Start reading without waiting

        # Leaving the block closes `send`, which ends the consumer's loop
        async with send, anyio.create_task_group() as producers:
            for call_id in (101, 102):
                producers.start_soon(produce, send, call_id, Urgency("High"), 0.02)
                producers.start_soon(produce, send, call_id, Routing("Billing"), 0.03)
                keywords = Keywords(["refund", "vip"])
                producers.start_soon(produce, send, call_id, keywords, 0.04)


anyio.run(main)
