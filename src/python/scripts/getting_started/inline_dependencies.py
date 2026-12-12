# Demonstrates: PEP 723 inline script metadata (compare to `#:package` in C#)
# Guide: docs/pages/getting-started.md#use-single-file-scripts
# Run:   uv run python src/python/scripts/getting_started/inline_dependencies.py
# /// script
# requires-python = ">=3.15"
# dependencies = ["pydantic>=2.10"]
# ///
from pydantic import BaseModel


class Candidate(BaseModel):
    name: str
    yoe: int


ada = Candidate(name="Ada Lovelace", yoe=10)
print(ada.model_dump_json())
