# Demonstrates: for loops over iterables and ranges
# Guide: docs/pages/basics/iteration.md#for-and-foreach
# Run:   uv run python src/python/scripts/basics/iteration/for_loops.py

for i in range(3):
    print(i)

entries = ["Tomi", "Rascal", "Puck"]

for entry in entries:
    print(entry)

# Step and reverse
print(list(range(0, 10, 3)))
print(list(reversed(entries)))

# for ... else runs when the loop did not break
for entry in entries:
    if entry == "Zed":
        break
else:
    print("No Zed found")
