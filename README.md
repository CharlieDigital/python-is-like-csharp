# Python is Like C#

See: https://python-is-like-csharp.chrlschn.dev

> **Disclosure:** This guide is an **AI-translated edition** of the original, human-written [TypeScript is Like C#](https://typescript-is-like-csharp.chrlschn.dev/) guide (whose [git history](https://github.com/CharlieDigital/typescript-is-like-csharp) shows it was written by hand).  It is built as a **learning resource for humans** coming from Python who are evaluating C# and modern .NET (or C# developers mapping concepts back to modern typed Python).  All Python and C# code examples in this repository are runnable, type-checked, and verified in CI.

## Editions

| Language | Guide | Repo | AI Translated |
| --- | --- | --- | --- |
| TypeScript | https://typescript-is-like-csharp.chrlschn.dev | https://github.com/CharlieDigital/typescript-is-like-csharp | No |
| Python | https://python-is-like-csharp.chrlschn.dev | https://github.com/CharlieDigital/python-is-like-csharp | Yes |
| Rust | https://rust-is-like-csharp.chrlschn.dev | https://github.com/CharlieDigital/rust-is-like-csharp | Yes |

## What's Inside

- Side-by-side comparisons of modern typed Python (**Python 3.15**, **Pydantic v2**, **`uv`**, **`ty`**, **`ruff`**, **FastAPI**, **Litestar**, **SQLAlchemy / SQLModel**, **`pytest`**) and **C# 15 / .NET 11** (**Minimal APIs**, **Carter**, **EF Core 11**, **TUnit**, **Roslyn**).
- Explicit callouts whenever a C# pattern is *not* idiomatic Python, paired with the idiomatic Python alternative.
- Current performance and resource-efficiency benchmarks from [HttpArena](https://http-arena.com/) (TechEmpower is retired).
- Runnable companion code for every example: Python scripts under `src/python/` and `.NET 11` file-based apps under `src/csharp/fileapps/`.

## Quick Start with `mise`

This repository uses [`mise`](https://mise.jdx.dev/) to pin toolchains (`.NET 11`, Python `3.15`, `uv`, Node `24`, Yarn `4`) and define repo tasks:

```shell
# Install pinned toolchains
mise trust && mise install

# Sync Python environment (uv + Pydantic + ty + ruff + pytest)
mise run py:sync

# Install docs dependencies and run the local dev server
mise run docs:install
mise run docs:dev
```

## Verifying Examples

```shell
# Type-check with ty, lint with ruff, run pytest & all standalone Python scripts
mise run py:typecheck
mise run py:lint
mise run py:test
mise run py:scripts

# Build C# solution projects and run all .NET 11 file-based apps
mise run cs:build
mise run cs:fileapps

# Run everything (Python + C# + VitePress production build)
mise run verify
```

## Contributing

Fork and open a PR!  Most of the guide is Markdown under `docs/pages/`.  See the original [TypeScript is Like C#](https://typescript-is-like-csharp.chrlschn.dev/) guide for the inspiration and author's voice.
