# How Do I Set up Formatters & Type Checkers?

A formatter settles routine layout choices before a code review begins. A linter catches suspicious patterns, and a type checker catches mismatched types. Run all three alongside tests, especially when reviewing code written by an AI agent: a clean format does not prove that the program works.

Modern Python projects can use the Rust-powered [Ruff](https://docs.astral.sh/ruff/) for formatting and linting, with [ty](https://docs.astral.sh/ty/), mypy, or Pyright for type checking. Tool settings commonly live together in `pyproject.toml`, so local runs and CI can use the same rules. Ruff does not replace a type checker; each tool checks a different part of the code.

.NET includes [`dotnet format`](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-format), which can apply formatting and analyzer fixes using settings from `.editorconfig`. Roslyn analyzers report code quality and style issues during builds and in editors. For a more opinionated formatter, [CSharpier](https://csharpier.com/) offers an alternative with fewer formatting choices to debate.

## Python

Configure Ruff and ty in `pyproject.toml`, then run `ruff format`, `ruff check`, and `ty check`. This repository sets Ruff's target version and lint rules in that file. Its `mise run py:lint` and `mise run py:typecheck` tasks run the checks. Add a format check to CI as well.

```toml
[tool.ruff]
target-version = "py315"
line-length = 88

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "SIM"]
```

Keep annotations precise and address type errors rather than silencing them. Configure [ty rules](https://docs.astral.sh/ty/reference/configuration/) for the strictness your project needs.

## C#

[CSharpier](https://csharpier.com/) formats C#. A `.editorconfig` configures editor conventions and Roslyn analyzer severities; it does not make CSharpier follow every `dotnet format` rule. Run analyzers in builds and treat warnings as errors when the project is ready:

```xml
<PropertyGroup>
  <TreatWarningsAsErrors>true</TreatWarningsAsErrors>
  <EnforceCodeStyleInBuild>true</EnforceCodeStyleInBuild>
</PropertyGroup>
```

See [Microsoft's code style options](https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/code-style-rule-options) for `.editorconfig` settings.

## Install and Run

Ruff formats and lints; ty checks types. Both are written in Rust and run quickly enough to use while editing. Speed matters when an AI agent changes several files: fast feedback catches a bad import or incompatible type before that change spreads.

<CodeSplitter>
  <template #left>

```shell
uv add --dev ruff ty
uv run ruff format .
uv run ruff check .
uv run ty check src/python
```

  </template>
  <template #right>

```shell
dotnet new tool-manifest
dotnet tool install csharpier
dotnet tool restore
dotnet csharpier format .
dotnet build
```

  </template>
</CodeSplitter>

The manifest pins the local .NET tool version. Commit it along with the Python lockfile so the team runs the same tools. Check the [CSharpier CLI docs](https://csharpier.com/docs/CLI) when upgrading its version.

## Check in CI

A formatter changes files locally. In CI, ask it to report differences instead. Linting and type checking are separate steps: a nicely formatted program can still contain a type error.

<CodeSplitter>
  <template #left>

```shell
uv run ruff format --check .
uv run ruff check src/python
uv run ty check src/python
```

  </template>
  <template #right>

```shell
dotnet csharpier check .
dotnet build -warnaserror
```

  </template>
</CodeSplitter>

The repository uses `mise` to name its checks. Its existing tasks run `uv run ruff check src/python` and `uv run ty check src/python`:

```toml
[tasks."py:lint"]
run = "uv run ruff check src/python"

[tasks."py:typecheck"]
run = "uv run ty check src/python"
```

Run them with `mise run py:lint` and `mise run py:typecheck`. These tasks do not run the formatter, so invoke its check separately if your CI requires it.

## Editor Setup

Install the Ruff editor extension and enable format on save for Python. Configure the ty integration supported by your editor, or run `mise run py:typecheck` in a terminal. Use the CSharpier extension for C# formatting. The editor and CI should use compatible tool versions.

Here's the shape to look for in VS Code settings:

```json
{
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.formatOnSave": true
  },
  "[csharp]": {
    "editor.defaultFormatter": "csharpier.csharpier-vscode",
    "editor.formatOnSave": true
  }
}
```

Formatting on save is convenient, but it only covers files saved in that editor. CI is still the shared gate. A teammate using another editor should get the same results from the command line.

## Pre-commit Hooks

A hook can run checks before a commit. Install [pre-commit](https://pre-commit.com/) and configure hooks for the versions your project pins. Keep the full checks in CI too: local hooks can be skipped, and a file-only hook may miss errors involving other files.

For example, a local hook can call the repository's tasks:

```yaml
repos:
  - repo: local
    hooks:
      - id: python-lint
        name: Python lint
        entry: mise run py:lint
        language: system
        pass_filenames: false
      - id: python-types
        name: Python types
        entry: mise run py:typecheck
        language: system
        pass_filenames: false
```

Run `pre-commit install` to install the hook. Since these tasks check the source tree, `pass_filenames: false` avoids passing a list of staged paths to them.

## What Each Check Catches

<CodeSplitter>
  <template #left>

```python
def greet(name: str) -> str:
    return f"Hello, {name}"

message = greet("Ada")
```

  </template>
  <template #right>

```csharp
static string Greet(string name) {
  return $"Hello, {name}";
}

var message = Greet("Ada");
```

  </template>
</CodeSplitter>

A formatter controls whitespace and layout. Ruff's lint rules catch issues such as unused imports. `ty` checks that calls and return values agree with annotations. Roslyn performs C# compiler and analyzer checks during the build.

An annotation does not validate external JSON at runtime. Validate input with Pydantic at the boundary and use the type checker for the code that follows. Tests still need to cover behavior that a type signature cannot express.

## Choosing Analyzer Rules

`.editorconfig` can set C# style preferences and analyzer severity. For instance:

```ini
root = true

[*.cs]
indent_style = space
indent_size = 2
csharp_new_line_before_open_brace = none
dotnet_diagnostic.IDE0005.severity = warning
```

`TreatWarningsAsErrors` applies to build warnings, not only formatting. Introduce it with a plan for existing warnings. `EnforceCodeStyleInBuild` makes applicable style analysis run in the build; the installed SDK and analyzer settings determine which diagnostics run.

CSharpier has its own formatting choices. If exact brace placement matters, try `dotnet format` with `.editorconfig` instead and check the output before choosing a team default. Avoid running two formatters that repeatedly undo each other's changes.
