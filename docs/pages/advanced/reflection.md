# Reflection

Python is a reflective language by default.  Classes are live objects, every instance carries a `__dict__`, and `getattr`, `setattr`, `dir`, and `isinstance` are everyday builtins.  Type annotations are kept at runtime too (as `__annotations__`), which is exactly why Pydantic, FastAPI, and `dataclasses` can read your type hints and build validators, request parsers, and OpenAPI schemas from them.

In C#, the compiler bakes full type metadata straight into the compiled assembly -- types, properties, parameter types, generics, attributes, and visibility.  [`System.Reflection`](https://learn.microsoft.com/en-us/dotnet/fundamentals/reflection/overview) lets you read that metadata at runtime, which is how .NET's DI container, EF Core, ASP.NET Core routing, and `System.Text.Json` work without making you write a second schema by hand.

So the *capability* is similar, but the *feel* is different.  In Python, reflection is just ordinary code that you can run against anything at any time (including patching things at runtime).  In C#, reflection is a read-mostly view of immutable, compiler-checked metadata, and it comes with a cost and a few caveats we'll cover [at the end](#the-catch-performance-and-native-aot).

## Inspecting Types and Properties

In Python, the class is an object, so you can inspect the *type itself* with zero instances in memory (`get_type_hints(Contact)`).  In C#, you write `typeof(Contact)` to get the same thing.  In both cases you get the declared types, rather than whatever values happen to sit on one particular instance:

<CodeSplitter>
  <template #left>

```python{13,15}
from dataclasses import dataclass
from typing import get_type_hints

@dataclass
class Contact:
    first_name: str
    last_name: str
    age: int

ada = Contact("Ada", "Lovelace", 36)

# Inspect the class; no instance needed
hints = get_type_hints(Contact)
for name, hint in hints.items():
    val = getattr(ada, name)
    print(f"{name} ({hint.__name__}) = {val}")

# first_name (str) = Ada
# last_name (str) = Lovelace
# age (int) = 36
```

  </template>
  <template #right>

```csharp{12,14-15}
using System.Reflection;

record Contact(
  string FirstName,
  string LastName,
  int Age
);

var ada = new Contact("Ada", "Lovelace", 36);

// Inspect the type; no instance needed
var props = typeof(Contact).GetProperties();
foreach (var prop in props) {
  var val = prop.GetValue(ada);
  var type = prop.PropertyType.Name;
  Console.WriteLine(
    $"{prop.Name} ({type}) = {val}"
  );
}

// FirstName (String) = Ada
// LastName (String) = Lovelace
// Age (Int32) = 36
```

  </template>
</CodeSplitter>

The C# types come back as exact CLR types (`Int32`, `Decimal`, `DateOnly`, generic arguments, and nullability info).  The Python hints are whatever you wrote in the annotation: `str`, `int`, `list[int]`, `int | None`, or a `Literal`.

::: tip Idiomatic Python: `get_type_hints`, not `__annotations__`
`obj.__annotations__` returns the raw annotations, which can be strings (`from __future__ import annotations`, forward references).  [`typing.get_type_hints()`](https://docs.python.org/3/library/typing.html#typing.get_type_hints) resolves them to real types, and walks base classes too.  For dataclasses, [`dataclasses.fields()`](https://docs.python.org/3/library/dataclasses.html#dataclasses.fields) gives you the richer view (defaults, `init`, `repr`), and for Pydantic it's `Model.model_fields`.  The standard library's [`inspect`](https://docs.python.org/3/library/inspect.html) module covers functions (`inspect.signature`), classes (`inspect.getmembers`), and source code.
:::

::: warning Hints are not enforced
The `int` in `age: int` is a label, not a guarantee.  A plain dataclass will happily store `"36"` there at runtime, and `ty` is the thing that complains (at check time).  In C#, the CLR type really is `Int32`, and assigning a string doesn't compile.  If you want runtime enforcement in Python, use a Pydantic `BaseModel`.  See [JSON Serialization](./json-serialization.md).
:::

## Reading Custom Attributes

Where reflection gets genuinely useful on a backend is pairing it with custom attributes (say, redacting sensitive fields in logs, mapping database columns, or registering API routes).

In C#, attributes are baked into the compiled assembly and `GetCustomAttribute<T>()` reads them straight off the `PropertyInfo`.  Python has no attribute syntax like `[Sensitive]` on a property, but it has a direct and idiomatic analogue: **`Annotated[T, metadata]`**.  Anything after the first argument is arbitrary metadata that you can read back with `get_type_hints(..., include_extras=True)`:

<CodeSplitter>
  <template #left>

```python{4,10,15-17,19-22}
from dataclasses import dataclass
from typing import Annotated, get_type_hints

class Sensitive:
    """Marker: keep out of logs."""

@dataclass
class Driver:
    name: str
    license_number: Annotated[str, Sensitive()]
    vehicle: str

d = Driver("Charles", "DL-12345", "Minivan")

hints = get_type_hints(
    Driver, include_extras=True
)
for name, hint in hints.items():
    meta = getattr(hint, "__metadata__", ())
    hidden = any(
        isinstance(m, Sensitive) for m in meta
    )
    val = getattr(d, name)
    if hidden:
        val = "[REDACTED]"
    print(f"{name}: {val}")
```

  </template>
  <template #right>

```csharp{3-4,8,19-20}
using System.Reflection;

[AttributeUsage(AttributeTargets.Property)]
class SensitiveAttribute : Attribute;

record Driver(
  string Name,
  [property: Sensitive] string LicenseNumber,
  string Vehicle
);

var d = new Driver(
  "Charles", "DL-12345", "Minivan"
);

var props = typeof(Driver).GetProperties();

foreach (var p in props) {
  var attr = p.GetCustomAttribute<
    SensitiveAttribute>();
  var val = attr != null
    ? "[REDACTED]" : p.GetValue(d);
  Console.WriteLine($"{p.Name}: {val}");
}

// Name: Charles
// LicenseNumber: [REDACTED]
// Vehicle: Minivan
```

  </template>
</CodeSplitter>

Notice also the `[property: Sensitive]` target on a positional `record`: without `property:`, C# attaches the attribute to the constructor parameter instead of the generated property.  Python doesn't have that trap since the annotation sits right on the field.

If this looks familiar, it should: it's the same mechanism that Pydantic (`Annotated[int, Field(ge=0)]`) and FastAPI (`Annotated[Session, Depends(get_session)]`) use to attach behavior to a type.  Check out the full side-by-side comparison in [Decorators vs Attributes](../intermediate/decorators-vs-attributes.md).

## Assembly Scanning and Type Discovery

Another pattern you'll see in almost every real .NET backend (DI registration, MediatR handlers, EF Core entity configs, plugin loaders) is scanning an assembly for every class that implements an interface or carries an attribute, then instantiating them with `Activator.CreateInstance`.

Python has no "assembly" to scan.  There's no manifest of every type in your app, because types only exist once their module has been **imported**.  But once they exist, every class knows its direct subclasses:

<CodeSplitter>
  <template #left>

```python{12,21-23}
class Module:
    initialize_on_startup = False

    def init(self) -> None: ...

def module_initializer[T: type[Module]](
    cls: T,
) -> T:
    cls.initialize_on_startup = True
    return cls

@module_initializer
class AppModule(Module):
    def init(self) -> None:
        print("Initialized the app module")

class OtherModule(Module):
    def init(self) -> None:
        print("Initialized the other module")

for t in Module.__subclasses__():
    if t.initialize_on_startup:
        t().init()
# "Initialized the app module"
```

  </template>
  <template #right>

```csharp{3-5,9-10,14-15}
using System.Reflection;

var moduleTypes = Assembly
  .GetExecutingAssembly()
  .GetTypes()
  .Where(t => typeof(Module)
    .IsAssignableFrom(t)
    && !t.IsInterface
    && t.IsDefined(
      typeof(ModuleInitializerAttribute))
  );

foreach (var type in moduleTypes) {
  var module = (Module)
    Activator.CreateInstance(type)!;
  module.Init();
}
// "Initialized the app module"
```

  </template>
</CodeSplitter>

In Python, nothing knows a class exists until its file has been `import`ed (so frameworks either make you list every provider explicitly or walk the filesystem with globs at startup).  In .NET, the assembly already carries a manifest of every type inside it.

::: tip Idiomatic Python: explicit registration beats scanning
`__subclasses__()` is a legitimate tool, but Python code usually avoids "find everything that matches" magic.  The common patterns are:

- A **decorator-based registry** (`@register`) or `__init_subclass__`, so a class registers itself the moment it's defined.
- **Explicit wiring**: FastAPI's `app.include_router(...)` and `Depends(...)` list what's wired right in the code, where `ty` and your IDE can follow it.
- **Entry points** for real plugin systems: [`importlib.metadata.entry_points(group="myapp.plugins")`](https://docs.python.org/3/library/importlib.metadata.html#entry-points) discovers installed packages that opt in, and `pkgutil.iter_modules` + `importlib.import_module` imports every module in a package so their classes exist to be found.

The explicit versions read better in code review and are much friendlier to type checkers.
:::

::: tip In practice (C#): use Scrutor for DI scanning
In real .NET apps, you rarely hand-roll that `Assembly.GetTypes()` loop just to wire up dependency injection.  [Scrutor](https://github.com/khellang/scrutor) is the standard utility for this -- it adds a fluent `.Scan(...)` extension onto `IServiceCollection` so you can auto-register services by convention or interface in a few lines:

```csharp{1-5}
builder.Services.Scan(scan => scan
  .FromAssemblyOf<Program>()
  .AddClasses(classes => classes.AssignableTo<IService>())
  .AsImplementedInterfaces()
  .WithScopedLifetime());
```

You'll see this used in the [OpenAPI how-to](../how-to/openapi-bindings.md) to register every endpoint.
:::

Check out the full side-by-side comparison with Python decorators in [Decorators vs Attributes](../intermediate/decorators-vs-attributes.md#example-module-registration).

## Invoking Methods Dynamically

In Python, calling a method by string name is `getattr(obj, name)(...)`.  In C#, it's more ceremonial via `GetMethod` and `Invoke`.  In both languages the runtime, not the compiler, checks the argument count and types:

<CodeSplitter>
  <template #left>

```python{8-9,14}
class Greeter:
    def greet(self, name: str) -> str:
        return f"Hello, {name}!"

greeter = Greeter()
method_name = "greet"  # From config, say

method = getattr(greeter, method_name)
result = method("Ada")

print(result)  # "Hello, Ada!"

# Wrong arity: TypeError at call time
method("Ada", "Turing")
```

  </template>
  <template #right>

```csharp{9-10,15}
using System.Reflection;

class Greeter {
  public string Greet(string name) =>
    $"Hello, {name}!";
}

var greeter = new Greeter();
var method = typeof(Greeter).GetMethod("Greet");
var result = method?.Invoke(greeter, ["Ada"]);

Console.WriteLine(result); // "Hello, Ada!"

// Wrong arity: TargetParameterCountException
method?.Invoke(greeter, ["Ada", "Turing"]);
```

  </template>
</CodeSplitter>

`getattr` returns `Any`, so `ty` stops checking at that line.  The arguments to `method(...)` are no longer verified against `greet`'s signature, and a typo in `method_name` becomes an `AttributeError` at runtime.  `method?.Invoke(...)` in C# has a similar problem: `GetMethod` returns `null` for a misspelled name, and `Invoke` takes `object?[]`.

::: tip Idiomatic Python: dispatch with a dict (or `match`), not with `getattr`
If the set of valid names is known (and it almost always is), a dictionary of callables keeps the type checking alive:

```python
handlers = {"greet": greeter.greet}

handlers["greet"]("Ada")  # `ty` checks this call
```

Use `getattr` for genuinely dynamic things (plugins, ORMs, proxies).  For checking a call before you make it, [`inspect.signature(fn).bind(*args)`](https://docs.python.org/3/library/inspect.html#inspect.Signature.bind) raises the same `TypeError` without running the function.
:::

## The Catch: Performance and Native AOT

Reflection is great for startup wiring, tests, and tooling, ***not*** for tight per-request hot paths.  On the C# side:

- **Runtime overhead**: Looking up `PropertyInfo` / `MethodInfo` and calling `.GetValue()` or `.Invoke()` allocates and bypasses normal JIT inlining.  Scanning once at startup (like registering DI services) is fine; doing it inside a loop handling 10,000 requests/sec will show up fast in a profiler.
- **Native AOT and trimming**: When you publish with [Native AOT](https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/), the linker strips unreferenced types and metadata to keep the binary small.  Code that relies on `Assembly.GetTypes()` or reflection-based serialization breaks unless those types are explicitly preserved.

Python doesn't have that second problem because there's no compiled-metadata trimming: the interpreter has all of it at hand.  The cost shows up differently.  Introspection happens at *import time* (Pydantic reads your annotations and builds a validator when the class body finishes, FastAPI reads your function signatures when you register a route), so the work is done once and then cached.  A plain `getattr` is a dictionary lookup and is cheap.  The thing to avoid is calling `inspect.signature()` or `get_type_hints()` inside a hot loop, since they re-walk the annotations every time.  (And if you freeze a Python app with PyInstaller or Nuitka, dynamic imports that scanners can't see are the usual thing that goes missing, which is the same problem in different clothes.)

::: tip Prefer Source Generators for hot paths and AOT (C#)
Modern .NET increasingly replaces runtime reflection with [**Roslyn Source Generators**](./source-generation-roslyn.md).  You write the exact same attributes (like `[JsonSerializable]` in [JSON Serialization](./json-serialization.md#unions)), and the compiler generates plain C# code at build time -- zero startup scanning, zero boxing, and full Native AOT support.
:::

|Approach|Runs When|Startup / Hot-Path Cost|Native AOT Friendly?|Good For|
|--|--|--|--|--|
|**Python introspection** (`inspect`, `get_type_hints`, `getattr`)|At runtime (usually import time)|Cheap per call; avoid in hot loops|Not applicable|Validation, routing, DI, plugins, tests|
|**Runtime reflection** (`System.Reflection`)|At runtime|Slower; allocates on invoke|Limited (trimming risks)|Startup DI wiring, plugins, dev tools, tests|
|**Source generators** (Roslyn)|At build time|Zero (emits plain C#)|Yes|Serialization (`JsonSerializerContext`), regex, logging, DI|

## Run the Examples

Each example on this page has a runnable Python script (`uv run python <file>`) and a runnable `.NET 11` file-based app in the repo:

|Topic|Python|C#|
|--|--|--|
|Inspecting types and properties|[`inspect_type_metadata.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/advanced/reflection/inspect_type_metadata.py)|[`inspect-type-metadata.cs`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/csharp/fileapps/advanced/reflection/inspect-type-metadata.cs)|
|Reading custom attributes to redact fields|[`read_custom_attributes.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/advanced/reflection/read_custom_attributes.py)|[`read-custom-attributes.cs`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/csharp/fileapps/advanced/reflection/read-custom-attributes.cs)|
|Discovering `Module` implementations|[`subclass_module_discovery.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/advanced/reflection/subclass_module_discovery.py)|[`attribute-module-discovery.cs`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/csharp/fileapps/advanced/reflection/attribute-module-discovery.cs)|
|Looking up and invoking a method by name|[`invoke_method_dynamically.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/advanced/reflection/invoke_method_dynamically.py)|[`invoke-method-dynamically.cs`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/csharp/fileapps/advanced/reflection/invoke-method-dynamically.cs)|

```shell
uv run python src/python/scripts/advanced/reflection/inspect_type_metadata.py
dotnet run src/csharp/fileapps/advanced/reflection/inspect-type-metadata.cs
```

Official docs: Python's [`inspect`](https://docs.python.org/3/library/inspect.html) and [`typing.get_type_hints`](https://docs.python.org/3/library/typing.html#typing.get_type_hints), plus [Reflection in .NET](https://learn.microsoft.com/en-us/dotnet/fundamentals/reflection/overview) and [Attributes](https://learn.microsoft.com/en-us/dotnet/csharp/advanced-topics/reflection-and-attributes/).
