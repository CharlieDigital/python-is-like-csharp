# Getting Started

You need two toolchains to follow along: Python 3.15 (with `uv`, `ty`, and `ruff`) and the .NET 11 SDK.  You probably have the Python half already.

## Get the Toolchains

Download the .NET 11 SDK from [the official download page](https://dotnet.microsoft.com/en-us/download/dotnet/11.0), or install everything with [`mise`](https://mise.jdx.dev/).  This repo includes a `mise.toml` that pins `.NET 11`, Python `3.15`, `uv`, Node, and Yarn.

### Quick Setup with `mise`

[`mise`](https://mise.jdx.dev/getting-started.html) manages Python, `uv`, `.NET`, and Node from one CLI.  Install it for your platform (the shell-specific scripts also wire up shell activation):

::: code-group

```shell [macOS (zsh)]
curl -fsSL https://mise.run/zsh | sh
# Restart your terminal, or: source ~/.zshrc
```

```shell [Linux (bash)]
curl -fsSL https://mise.run/bash | sh
# Restart your terminal, or: source ~/.bashrc
```

```powershell [Windows (PowerShell)]
irm https://mise.run/powershell | iex
# Or via winget: winget install jdx.mise
```

:::

Then install the pinned tools from this repo's `mise.toml`, or pick them one at a time:

```shell
# Inside this repo (reads mise.toml: Python 3.15, uv, .NET 11, Node 24)
mise trust && mise install

# Or install globally on your machine
mise use -g python@3.15 uv dotnet@11
python --version  # 3.15.x
dotnet --version  # 11.0.x
```

::: info Do I need Windows to write C#?
Definitely not!  That's a myth and one of the purposes of this guide is to help shed these myths!

I work on C# on macOS full time.  The experience in VS Code isn't any different from Python: just as you would add the Python extension, install the C# extension as well.
:::

## Python Quick Commands

If you already live in `uv`, skip ahead.  If you are a C# developer, this is the Python equivalent of `dotnet new`, `dotnet add package`, `dotnet build`, and `dotnet format`:

|Task|Python|.NET|
|--|--|--|
|New project|`uv init my-app`|`dotnet new console -o my-app`|
|Add a package|`uv add pydantic`|`dotnet add package Humanizer`|
|Run|`uv run python main.py`|`dotnet run`|
|Type check|`uv run ty check`|`dotnet build`|
|Lint|`uv run ruff check`|`dotnet build` (analyzers)|
|Format|`uv run ruff format`|`dotnet format`|
|Test|`uv run pytest`|`dotnet test`|

The type checker is the part that surprises C# developers.  In C#, the compiler is the type checker.  In Python, the interpreter ignores your annotations and a separate tool, [`ty`](https://docs.astral.sh/ty/), reads them:

```shell
uv init my-app && cd my-app
uv add --dev ty ruff
uv run ty check
uv run ruff check
```

::: tip Run the checker on every save
`ty` is fast enough to run on every file save, so wire it into your editor and into CI.  An agent that edits your code gets the same fast signal; see [C# for the AI Age](csharp-for-the-ai-age.md#the-agentic-inner-loop).
:::

### Type Check and Lint

Here is what a type error looks like.  This code runs fine in Python, and `ty` still rejects it:

```python
def greet(name: str, times: int = 1) -> str:
    return ", ".join([f"Hello, {name}"] * times)

greet("Ada Lovelace", times="2")
# error[invalid-argument-type]: Argument to function `greet`
#   is incorrect: Expected `int`, found `Literal["2"]`
```

In C#, the equivalent mistake does not compile at all.  That is the difference between *a tool you chose to run* and *the build itself*.

## Get an IDE

There are a few primary IDEs for each language:

|IDE|Platforms|Pricing|Great For...|
|--|--|--|--|
|VS Code|Linux, macOS, Windows|Free|Both languages.  Python: the Python extension plus the [`ty` editor integration](https://docs.astral.sh/ty/editors/).  C#: the [C# extension](https://marketplace.visualstudio.com/items?itemName=ms-dotnettools.csharp) (or the [C# DevKit extension](https://marketplace.visualstudio.com/items?itemName=ms-dotnettools.csdevkit) if you like visual project and solution management)|
|Cursor|Linux, macOS, Windows|Free tier|Same extensions as VS Code; use the Cursor provided C# extension or install [Dotrush](https://open-vsx.org/extension/nromanov/dotrush)|
|PyCharm|Linux, macOS, Windows|[Free community and pro tiers](https://www.jetbrains.com/pycharm/)|Python projects and Django developers who like JetBrains IDEs|
|Rider|Linux, macOS, Windows|[Free for non-commercial use](https://www.jetbrains.com/rider/buy/?section=personal&billing=yearly)|All .NET project types, devs who like JetBrains IDEs, devs who need the BEST refactoring tools|
|Visual Studio|Windows|[Free community license](https://visualstudio.microsoft.com/downloads/)|All .NET project types|

Of course, [you can also use `vim`](https://github.com/OmniSharp/omnisharp-vim)!

::: tip
VS Code with the C# or DevKit extension is perfectly fine even for large .NET codebases.  I strongly recommend starting there since you are probably already using it for your Python work!

Where JetBrains Rider shines is when you need to do complex refactorings.
:::

## Use Single-File Scripts

Both ecosystems now have a "just write a file and run it" story.  Python has had it forever; C# caught up with [file-based apps](https://learn.microsoft.com/en-us/dotnet/core/sdk/file-based-apps) in .NET 10.

<CodeSplitter>
  <template #left>

```shell
mkdir script-demo
cd script-demo
echo 'print("Easy!")' > app.py
uv run python app.py
# Easy!
```

  </template>
  <template #right>

```shell
mkdir file-app-demo
cd file-app-demo
echo 'Console.WriteLine("Easy!");' > app.cs
dotnet run app.cs
# Easy!
```

  </template>
</CodeSplitter>

If you've cloned this repo, you can run any of the standalone examples the same way:

<CodeSplitter>
  <template #left>

```shell
uv run python \
  src/python/scripts/getting_started/hello.py
```

  </template>
  <template #right>

```shell
dotnet run \
  src/csharp/fileapps/getting-started/app.cs
```

  </template>
</CodeSplitter>

The examples live under [`src/python/scripts/`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/python/scripts) and [`src/csharp/fileapps/`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/csharp/fileapps).

### Packages in a Single File

Need a package?  Python uses [PEP 723 inline script metadata](https://packaging.python.org/en/latest/specifications/inline-script-metadata/) and `uv` reads it.  C# uses `#:package` directives.

<CodeSplitter>
  <template #left>

```python{1-4}
# /// script
# requires-python = ">=3.15"
# dependencies = ["pydantic>=2.10"]
# ///
from pydantic import BaseModel


class Candidate(BaseModel):
    name: str
    yoe: int


ada = Candidate(name="Ada Lovelace", yoe=10)
print(ada.model_dump_json())
```

  </template>
  <template #right>

```csharp{1-2}
#:package Humanizer@2.14.1
#:property PublishAot=false

using Humanizer;
using System.Text.Json;

var ada = new Candidate("ada lovelace", 10);
Console.WriteLine(JsonSerializer.Serialize(ada));
Console.WriteLine(
  ada.Name.Humanize(LetterCasing.Title)
);

record Candidate(string Name, int Yoe);
```

  </template>
</CodeSplitter>

Run the Python version with `uv run --script app.py` (`uv` creates a throwaway environment with `pydantic` installed) and the C# version with `dotnet run app.cs`.

::: tip Idiomatic Python: pin the interpreter with the script
The `requires-python` line is the equivalent of the target framework in a `.csproj`.  Always include it, so the script does not silently run on an older interpreter that cannot parse `def first[T](...)` generics.
:::

The [.NET 11 SDK](https://learn.microsoft.com/en-us/dotnet/core/whats-new/dotnet-11/sdk) also supports `dotnet run app.cs -e KEY=VALUE` and `dotnet format app.cs`, and you can convert a file-based app to a full `.csproj` whenever it outgrows a single file.

::: tip Reflection and JSON
In .NET 11, file-based apps default to `PublishAot=true`, which turns off reflection-based `System.Text.Json`.  Add `#:property PublishAot=false` at the top of the file when calling `JsonSerializer.Serialize(...)`, or use a source-generated `JsonSerializerContext`.
:::

This is the easiest way to start writing simple console apps and you can even build web APIs by adding in standard packages and SDKs!

<CodeSplitter>
  <template #left>

```python
# /// script
# dependencies = ["fastapi", "uvicorn"]
# ///
import uvicorn
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def root() -> str:
    return "Hello World!"


uvicorn.run(app, port=5000)
# uv run --script app.py
# curl http://localhost:5000
```

  </template>
  <template #right>

```csharp
#:sdk Microsoft.NET.Sdk.Web
// 👆 Pulls in the Web API SDK

var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

// 👇 A single endpoint
app.MapGet("/", () => "Hello World!");

app.Run();

// dotnet run app.cs
// curl http://localhost:5000
```

  </template>
</CodeSplitter>

::: warning Web servers are not scripts
The two web examples above run until you stop them.  In this repo, long-running apps live in dedicated project folders (`src/python/fastapi-app/`, `src/csharp/webapi-minimal/`) and not under `scripts/` or `fileapps/`, because CI runs every script to completion.
:::
