# Demonstrates: PEP 695 type aliases and NewType for domain types
# Guide: docs/pages/basics/types.md#aliases-and-newtype
# Run:   uv run python src/python/scripts/basics/types/type_aliases.py
from typing import NewType

type UserId = int
type Handler[T] = list[T] | None

CandidateId = NewType("CandidateId", int)


def load(candidate_id: CandidateId) -> str:
    return f"candidate {candidate_id}"


print(load(CandidateId(42)))
user_id: UserId = 7
print(user_id)
