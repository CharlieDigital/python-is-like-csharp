# Demonstrates: while loops and the do-while idiom
# Guide: docs/pages/basics/iteration.md#while-and-do-while
# Run:   uv run python src/python/scripts/basics/iteration/while_loops.py

count = 0

while count < 10:
    count += 1  # There is no ++

print(count)

# No do-while: loop forever, then break at the end
while True:
    count += 1
    if count >= 20:
        break

print(count)
