# Demonstrates: enumerate and zip instead of index juggling
# Guide: docs/pages/basics/iteration.md#enumerate-and-zip
# Run:   uv run python src/python/scripts/basics/iteration/enumerate_zip.py

pets = ["Tomi", "Rascal", "Puck"]
ages = [3, 5, 2]

# Not idiomatic: indexing with range(len(...))
for i in range(len(pets)):
    print(i, pets[i])

# Idiomatic
for i, pet in enumerate(pets):
    print(i, pet)

for pet, age in zip(pets, ages, strict=True):
    print(pet, age)

print(dict(zip(pets, ages, strict=True)))
