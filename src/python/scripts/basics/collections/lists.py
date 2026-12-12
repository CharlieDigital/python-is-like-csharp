# Demonstrates: Lists, copies, slices, and the "array" analogue
# Guide: docs/pages/basics/collections.md#arrays-and-lists
# Run:   uv run python src/python/scripts/basics/collections/lists.py

# Explicit type
pets: list[str] = ["Tomi", "Rascal", "Puck"]

# Implicit type
pets2 = ["Tomi", "Rascal", "Puck"]

# Copy
pets3 = [*pets2]

# Access
tomi = pets3[0]
print(tomi)

# Slice
print(pets3[0:2])

# Lists grow, like C# List<T>
friends = ["Christi"]
friends.append("Ram")
friends.append("Minli")
print(friends[1])

# tuple is the fixed, immutable cousin
frozen = ("Tomi", "Rascal", "Puck")
print(frozen[1:])
