# Demonstrates: dict (ordered) and lookups
# Guide: docs/pages/basics/collections.md#dictionaries
# Run:   uv run python src/python/scripts/basics/collections/dicts.py
from collections import Counter, defaultdict

name_to_age = {
    "Anne": 12,
    "Bert": 23,
    "Carl": 43,
}

name_to_age["Didi"] = 55

# Enumerate (insertion order is guaranteed)
for age in name_to_age.values():
    print(age)  # 12, 23, 43, 55

for name, age in name_to_age.items():
    print(name, age)

# Missing keys
print(name_to_age.get("Zed"))
try:
    name_to_age["Zed"]
except KeyError as err:
    print("KeyError", err)

# defaultdict and Counter
by_initial: defaultdict[str, list[str]] = defaultdict(list)
for name in name_to_age:
    by_initial[name[0]].append(name)
print(dict(by_initial))
print(Counter("mississippi").most_common(2))
