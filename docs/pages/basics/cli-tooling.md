# CLI and Tooling

The .NET SDK puts project creation, building, testing, and package management behind `dotnet`. Python has a collection of tools that work together. This guide uses `uv`, `ruff`, `ty`, `pytest`, and `mise`, which are also used in this repository.

## Initializing a Project

<CodeSplitter>
  <template #left>

```shell
uv init my-app
cd my-app
uv sync
```

  </template>
  <template #right>

```shell
dotnet new list
dotnet new console -o my-app
cd my-app
dotnet restore
```

  </template>
</CodeSplitter>

`uv init` creates a Python project and `uv sync` creates or updates its environment. `dotnet new list` lists available templates; `dotnet new webapi` is a useful starting point for a web service.

`mise` can pin the versions of Python, Node, .NET, and other tools for a repository. Run `mise install` after trusting the repository configuration. It also runs the tasks declared in `mise.toml`.

## File-Based Apps and Scripts

Python can run a single script without creating a project. `uv run` can also read inline script metadata that declares dependencies. A script should terminate when used in an automated task; a web server belongs in a dedicated app project.

<CodeSplitter>
  <template #left>

```shell
uv run python hello.py
uv run hello.py
```

  </template>
  <template #right>

```shell
dotnet run hello.cs
```

  </template>
</CodeSplitter>

A [C# file-based app](https://learn.microsoft.com/en-us/dotnet/core/sdk/file-based-apps) can declare a NuGet dependency with a `#:package` directive. Both approaches are handy for a small example before committing to a full project.

## Building and Checking

<CodeSplitter>
  <template #left>

```shell
uv build
uv run ruff check src
uv run ty check src
```

  </template>
  <template #right>

```shell
dotnet build
```

  </template>
</CodeSplitter>

`uv build` creates distributable artifacts, not a standalone executable. `ruff` checks style and common errors; `ty` checks annotations and type relationships. Neither replaces running the code and its tests.

`dotnet build` compiles the project and reports compiler diagnostics. The project can also enable analyzers. Both ecosystems benefit from running the same checks locally and in CI.

## Tests

<CodeSplitter>
  <template #left>

```shell
uv add --dev pytest
uv run pytest
```

  </template>
  <template #right>

```shell
dotnet new xunit -o tests
dotnet test tests
```

  </template>
</CodeSplitter>

`pytest` discovers and runs Python tests. A .NET test project uses a test framework and the SDK's test infrastructure. In each case, configure test dependencies in the project that owns the tests.

## Hot Reload

<CodeSplitter>
  <template #left>

```shell
uv run uvicorn app:app --reload
```

  </template>
  <template #right>

```shell
dotnet watch
dotnet watch --non-interactive
```

  </template>
</CodeSplitter>

The Python command assumes an installed Uvicorn and an ASGI app called `app` in `app.py`. Reload is for development; use an appropriate production server setup for deployment.

`dotnet watch` monitors a .NET project. The non-interactive option avoids a prompt when an edit needs a restart. See the [dotnet watch documentation](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-watch) for supported options.

![OpenAPI bindings generated on save using dotnet watch](../../assets/watch-build.gif)

## Adding Packages

<CodeSplitter>
  <template #left>

```shell
uv add fastapi
uv add --dev pytest
```

  </template>
  <template #right>

```shell
dotnet package add Serilog
dotnet reference add ../core/core.csproj
```

  </template>
</CodeSplitter>

`uv add` updates project metadata and the lockfile. `--dev` adds a development dependency. `dotnet package add` adds a NuGet package reference; `dotnet reference add` connects a local project. For Python workspace members, declare a workspace source as shown in [Packages and Projects](./projects.md#referencing-and-targeting).

## Command Map

|Task|Python|.NET|
|--|--|--|
|Create project|`uv init`|`dotnet new`|
|Install dependencies|`uv sync`|`dotnet restore`|
|Add dependency|`uv add`|`dotnet package add`|
|Run application|`uv run python app.py`|`dotnet run`|
|Build|`uv build`|`dotnet build`|
|Test|`uv run pytest`|`dotnet test`|
|Lint|`uv run ruff check`|Compiler and analyzers|
|Type check|`uv run ty check`|`dotnet build`|
|Run repo task|`mise run py:test`|`mise run cs:build`|

The commands overlap, but their outputs differ. In particular, a Python wheel is a distributable package while a .NET build produces compiled assemblies. Pick the command that matches the artifact or feedback you need.
