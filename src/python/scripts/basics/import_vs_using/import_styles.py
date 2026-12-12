# Demonstrates: the import forms (module, from, alias) next to C# using forms
# Guide: docs/pages/basics/import-vs-using.md#basics
# Run:   uv run python src/python/scripts/basics/import_vs_using/import_styles.py
# Namespace-style import: names stay behind the module (`json.dumps`)
import json

# Aliased import (like `using Txt = System.Text;`)
import math as m

# Named import (like `using static System.Math;`)
from math import pi, sqrt

# Named import with an alias (the TS `import { x as y }` shape)
from pathlib import Path as FilePath

print(json.dumps({"name": "Ada Lovelace"}))
print(m.floor(pi))  # 3
print(sqrt(16))  # 4.0
print(FilePath("Ada.txt").suffix)  # .txt

# Imports are ordinary statements, so they can live inside a function
# (rare, but handy to defer a slow import until it is needed)


def parse_when_needed(text: str) -> object:
    import tomllib

    return tomllib.loads(text)


print(parse_when_needed('name = "Ada"'))  # {'name': 'Ada'}
