# Demonstrates: Slicing strings
# Guide: docs/pages/basics/strings.md#substrings
# Run:   uv run python src/python/scripts/basics/strings/substrings.py

name = "Juan"
a = name[0:1]  # J
b = name[:1]  # J
c = name[-2]  # a
d = name[-2:]  # an
e = name[1:-2]  # u
print(a, b, c, d, e)

# Out-of-range slices are forgiving; indexing is not
print(name[1:100])


def char_at(text: str, index: int) -> str:
    return text[index]


try:
    char_at(name, 100)
except IndexError as err:
    print(err)
