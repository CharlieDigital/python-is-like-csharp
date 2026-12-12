# Demonstrates: set and ordered de-duplication
# Guide: docs/pages/basics/collections.md#sets
# Run:   uv run python src/python/scripts/basics/collections/sets.py

unique_ids: set[int] = set()
unique_ids.add(5)
unique_ids.add(1)
unique_ids.add(5)

for unique_id in sorted(unique_ids):
    print(unique_id)  # 1, 5

# A set does not promise insertion order; a dict does
print(list(dict.fromkeys([5, 1, 5])))  # [5, 1]

# Case-insensitive uniqueness
inputs = ["Ada", "ada"]
names = {name.casefold() for name in inputs}
print(len(names))  # 1

# Set algebra
print({1, 2, 3} & {2, 3, 4}, {1, 2} | {3})
