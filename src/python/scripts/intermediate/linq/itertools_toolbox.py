# Demonstrates: itertools and functools equivalents of common LINQ operators
# Guide: docs/pages/intermediate/linq.md#the-itertools-toolbox
# Run:   uv run python src/python/scripts/intermediate/linq/itertools_toolbox.py
from dataclasses import dataclass
from functools import reduce
from itertools import batched, chain, groupby, islice, pairwise, takewhile
from operator import attrgetter


@dataclass(frozen=True)
class Candidate:
    name: str
    position: str
    yoe: int


candidates = [
    Candidate("Ada", "backend", 5),
    Candidate("Alan", "frontend", 3),
    Candidate("Charles", "backend", 7),
    Candidate("Didi", "frontend", 2),
]

# OrderBy
by_yoe = sorted(candidates, key=attrgetter("yoe"))
print([c.name for c in by_yoe])

# GroupBy: itertools.groupby needs sorted input
by_position = sorted(candidates, key=attrgetter("position"))
for position, group in groupby(by_position, key=attrgetter("position")):
    print(position, [c.name for c in group])

# Skip / Take
print([c.name for c in islice(candidates, 1, 3)])

# TakeWhile
print([c.name for c in takewhile(lambda c: c.yoe > 2, candidates)])

# Chunk
print([[c.name for c in chunk] for chunk in batched(candidates, 2, strict=False)])

# Concat
print([c.name for c in chain(candidates[:1], candidates[3:])])

# Pairs of neighbors
print([(a.name, b.name) for a, b in pairwise(candidates)])

# Aggregate (reduce is legal, but a loop or sum() usually reads better)
total = reduce(lambda acc, c: acc + c.yoe, candidates, 0)
print(total)

# Any / All / Count
print(any(c.yoe > 6 for c in candidates))
print(all(c.yoe > 1 for c in candidates))
print(sum(1 for c in candidates if c.position == "backend"))

# FullJoin by hand (keys on both sides, missing side is None)
left = ["Ada", "Alan"]
right = ["Alan", "Didi"]
keys = dict.fromkeys([*left, *right])
rows = [(k if k in left else None, k if k in right else None) for k in keys]
print(rows)
