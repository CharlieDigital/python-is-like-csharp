# Demonstrates: LINQ-style queries with comprehensions and builtins
# Guide: docs/pages/intermediate/linq.md#filtering-and-projecting
# Run:   uv run python src/python/scripts/intermediate/linq/linq_operations.py
import json
from collections import defaultdict
from dataclasses import dataclass
from enum import StrEnum


class Position(StrEnum):
    FRONTEND = "frontend"
    BACKEND = "backend"
    DATABASE = "database"
    INFRA = "infra"


@dataclass(frozen=True)
class Candidate:
    name: str
    position: Position
    yoe: int
    tech: list[str]


candidates = [
    Candidate("Ada", Position.BACKEND, 5, ["C#", "Node.js", "Go"]),
    Candidate("Alan", Position.FRONTEND, 3, ["React", "Vue", "C#", "MongoDB"]),
    Candidate("Charles", Position.DATABASE, 7, ["Postgres", "MongoDB"]),
]


def log(payload: object) -> None:
    print(json.dumps(payload))


# Filter (Where)
backend = [c for c in candidates if c.position == Position.BACKEND]
log([c.name for c in backend])  # ["Ada"]

# Project (Select)
names = [c.name for c in candidates]
log(names)  # ["Ada", "Alan", "Charles"]

# Filter + project in one pass (Where + Select)
backend_names = [c.name for c in candidates if c.position == Position.BACKEND]
log(backend_names)  # ["Ada"]

# Find single (FirstOrDefault)
ada = next((c for c in candidates if c.name == "Ada"), None)
log(ada.name if ada else None)  # "Ada"

# Min / max (MinBy / MaxBy)
min_exp = min(candidates, key=lambda c: c.yoe)
max_exp = max(candidates, key=lambda c: c.yoe)
log(min_exp.name)  # "Alan"
log(max_exp.name)  # "Charles"

# Accumulate a map of tech to candidates (Aggregate)
tech_to_candidates: defaultdict[str, list[str]] = defaultdict(list)
for c in candidates:
    for t in c.tech:
        tech_to_candidates[t].append(c.name)

log(tech_to_candidates)

# Sum
total_yoe = sum(c.yoe for c in candidates)
log(total_yoe)  # 15

total_yoe_a = sum(c.yoe for c in candidates if c.name.startswith("A"))
log(total_yoe_a)  # 8
