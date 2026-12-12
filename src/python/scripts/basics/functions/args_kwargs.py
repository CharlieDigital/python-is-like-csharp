# Demonstrates: *args and **kwargs versus C# params
# Guide: docs/pages/basics/functions.md#unbounded-parameters
# Run:   uv run python src/python/scripts/basics/functions/args_kwargs.py


def fn(*args: str) -> None:
    for arg in args:
        print(arg, end="")
    print()


fn("a", "b", "c")  # abc

letters = ["x", "y", "z"]
fn(*letters)  # xyz (unpack a list into positional args)


# **kwargs collects extra keyword arguments into a dict
def tag(name: str, **attrs: str) -> str:
    rendered = " ".join(f'{key}="{value}"' for key, value in attrs.items())
    return f"<{name} {rendered}>"


print(tag("a", href="https://example.com", rel="noopener"))
options = {"class": "primary", "id": "go"}
print(tag("button", **options))
