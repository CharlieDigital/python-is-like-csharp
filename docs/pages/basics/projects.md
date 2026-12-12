# Packages and Projects

A Python project describes its dependencies and build metadata in `pyproject.toml`. A .NET project uses a `.csproj` file. Both can produce reusable libraries, and both can depend on packages from a registry or other projects in the same repository.

For Python, we'll use `uv` to manage the environment and lockfile. For C#, the .NET SDK works with [NuGet](https://www.nuget.org/) and project references. Let's set up a small API and a shared library.

## Project Files

A Python project might start with this `pyproject.toml`:

```toml
[project]
name = "contacts-api"
version = "0.1.0"
requires-python = ">=3.15"
dependencies = ["fastapi>=0.115"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

The project name identifies a distribution. It need not match the Python import package name. The build backend tells a build tool how to make a wheel or source distribution.

A C# project file declares the target framework and package references:

```xml
<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net11.0</TargetFramework>
    <Nullable>enable</Nullable>
  </PropertyGroup>
  <ItemGroup>
    <PackageReference Include="Serilog" Version="4.3.0" />
  </ItemGroup>
</Project>
```

The SDK selects build behavior. A class library usually uses `Microsoft.NET.Sdk`; an ASP.NET Core app uses the web SDK. Project files compile source into assemblies, while Python distributions normally ship Python source or wheels with compiled extensions.

## Adding Projects and References

A Python workspace and a .NET solution both group related projects, but they do different jobs. A `uv` workspace shares a lockfile and resolution across members. A solution groups .NET projects for commands and IDEs; each project still declares its own references.

### Setting Up the Workspace

<CodeSplitter>
  <template #left>

```shell
uv init --no-package
uv init --lib packages/core
uv init --package packages/api
```

  </template>
  <template #right>

```shell
dotnet new sln -n root
dotnet new classlib -o core
dotnet new webapi -o api
dotnet sln add core api
```

  </template>
</CodeSplitter>

Add workspace membership to the root `pyproject.toml`:

```toml
[tool.uv.workspace]
members = ["packages/*"]
```

The root project is also a workspace member. Each member has its own `pyproject.toml`, including a distinct project name. The directory name and the distribution name do not have to match.

A current .NET SDK creates a `.slnx` solution file. It is XML and lists the projects that belong to the solution:

```xml
<Solution>
  <Project Path="api/api.csproj" />
  <Project Path="core/core.csproj" />
</Solution>
```

A project reference is separate from solution membership. Adding both projects to the solution does not automatically let the API use types from the library.

### Referencing and Targeting

<CodeSplitter>
  <template #left>

```shell
# Distribution name is core
uv add --package api core
uv add --package api fastapi
uv run --package api pytest
```

  </template>
  <template #right>

```shell
dotnet reference add core --project api
dotnet package add Serilog --project api
dotnet build api
dotnet test
```

  </template>
</CodeSplitter>

For a local workspace dependency, declare the source in the consuming project's `pyproject.toml`:

```toml
[project]
name = "api"
version = "0.1.0"
dependencies = ["core"]

[tool.uv.sources]
core = { workspace = true }
```

`uv add --package api core` can add the dependency and workspace source when `core` is a workspace member. The source entry tells `uv` to use that member during resolution. Distribution metadata still declares `core` as a dependency for other installers.

::: tip Distribution names and imports
A distribution named `contacts-core` might provide `import contacts_core`. Use the distribution name in dependency declarations and the import package name in Python code.
:::

### Lockfiles and Reproducible Installs

`uv.lock` records the resolved dependency graph for the project or workspace. Commit it for an application so other developers and CI can use the same resolution. `uv sync --locked` checks that the lockfile is current and installs the environment without updating the lock.

.NET restores NuGet dependencies from the project references. For a locked NuGet restore, configure a `packages.lock.json` file and use `dotnet restore --locked-mode`. A solution file by itself is not a dependency lockfile.

|Workflow|Python with uv|.NET|
|--|--|--|
|Add remote dependency|`uv add fastapi`|`dotnet package add Serilog`|
|Add local project|Workspace source and dependency|`dotnet reference add`|
|Run in a member|`uv run --package api pytest`|`dotnet test api`|
|Build a project|`uv build --package core`|`dotnet build core`|
|Install from lock|`uv sync --locked`|`dotnet restore --locked-mode`|

The lock and environment are shared by workspace members, so incompatible member requirements can cause resolution to fail. That is useful feedback when the projects need to run together.

## Executing Commands

`pyproject.toml` has standardized entry points for installed applications, but it does not define a universal task-runner section. A `[project.scripts]` entry exposes a Python callable as a command; it is not the same thing as a shell task.

```toml
[project.scripts]
contacts = "contacts_api.cli:main"
```

Use a task runner such as [`mise`](https://mise.jdx.dev/tasks/) or a shell script for checks that combine several commands. This repository's `mise run py:test` is an example.

A `.csproj` can run commands as part of a build using MSBuild targets. Keep general developer tasks in a task runner when they do not belong to the build itself.

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net11.0</TargetFramework>
  </PropertyGroup>
  <Target Name="ShowBuild" AfterTargets="Build">
    <Message Text="Build complete" Importance="high" />
  </Target>
</Project>
```

`AfterTargets="Build"` attaches the target to a build. MSBuild supports conditions and `Exec` for external commands, but be careful with side effects: IDEs and CI can build more often than you expect.

Local .NET tools are another option for pinned developer utilities. A tool manifest in `.config/dotnet-tools.json` can be restored with `dotnet tool restore`. Python teams can pin developer tools in dependency groups and invoke them through `uv run`.

### File-Based Apps

A C# file-based app can reference a project without its own `.csproj`:

```csharp
#:project ../core/core.csproj

Console.WriteLine(core.Class1.Hi());
```

Python scripts can run directly with `uv run python script.py`; their imports still need to be available in the selected environment. For scripts with independent dependencies, `uv` also supports inline script metadata.

See [CLI and Tooling](./cli-tooling.md) for command comparisons and the [MSBuild reference](https://learn.microsoft.com/en-us/visualstudio/msbuild/msbuild-reference) for project file details.
