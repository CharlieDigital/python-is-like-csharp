# Demonstrates: Python has no labeled loops; extract a function
# Guide: docs/pages/basics/iteration.md#labeled-loops
# Run:   uv run python src/python/scripts/basics/iteration/nested_loop_exit.py


def scan() -> None:
    for row in [1, 2, 3]:
        for column in [1, 2, 3]:
            if column == 2:
                break  # C#: continue outer
            if row == 3:
                return  # C#: break outer
            print(f"{row}, {column}")


scan()
