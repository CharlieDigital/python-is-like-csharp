# Source Generation (Roslyn)

C#'s **Roslyn** compiler platform offers APIs for analyzing, compiling, and generating code.  With **source generators**, you can automate code generation at build time, which cuts runtime overhead and removes repetitive boilerplate.  Source generators can create DTOs, custom serialization, or mapping logic during compilation, so the repetitive parts stay consistent without anyone writing them by hand.

By generating code at build time, source generators move work from runtime to the build.  Classes or methods for serialization or dependency injection can be generated ahead of time, leaving the application lightweight and fast.  You also get less boilerplate, which leaves more room for business logic.

This also enables certain scenarios that are hard to pull off in Python: the output is plain, ordinary C# that the compiler type-checks like any other code, and it lands in the build output so tools can see it.

In this example below, we use Roslyn to generate a `ProductRepository` automatically when we add an entity type `Product`:

![Roslyn in action](../../assets/generate-code-2.gif)

## Runtime Generation in Python

Python solves the same problem (don't write the same code by hand) with a different mechanism: it generates code **at runtime**, as your modules are imported.  The three tools you'll meet are:

- **Class decorators.**  `@dataclass` reads your annotations and *writes* `__init__`, `__repr__`, and `__eq__` onto the class the moment it's defined.  `@functools.total_ordering` does the same for comparisons.
- **`__init_subclass__` and metaclasses.**  Hooks that run when a subclass is created, which is how ORMs (SQLAlchemy, SQLModel) and validation libraries (Pydantic) turn your class body into tables and validators.
- **`type(...)`, `make_dataclass`, `exec`.**  Build whole classes from data.  Powerful, and mostly a last resort.

Here are the same idea in both languages.  Python keeps the repository *generic* (so there's nothing to generate), while the C# generator writes a concrete class next to your entity:

<CodeSplitter>
  <template #left>

```python{4,10,20}
from dataclasses import dataclass

# 1. `@dataclass` writes __init__, __repr__
@dataclass
class Product:
    sku: str
    price: float

# 2. A generic base: no codegen needed
class Repository[T]:
    def __init__(self) -> None:
        self._items: dict[str, T] = {}

    def add(self, key: str, item: T) -> None:
        self._items[key] = item

    def get(self, key: str) -> T | None:
        return self._items.get(key)

class ProductRepository(Repository[Product]):
    pass

repo = ProductRepository()
repo.add("A-1", Product("A-1", 9.5))

print(repo.get("A-1"))
# Product(sku='A-1', price=9.5)
```

  </template>
  <template #right>

```csharp{2,7-8}
// 📃 Product.cs (you write this)
[Entity]
public record Product(string Sku, decimal Price);

// 📃 ProductRepository.g.cs
// (Roslyn writes this at build time)
public partial class ProductRepository
  : RepositoryBase<Product> {
  public Product? Get(string key) =>
    Items.GetValueOrDefault(key);

  public void Add(string key, Product item) =>
    Items[key] = item;
}

// 📃 Program.cs
var repo = new ProductRepository();
repo.Add("A-1", new Product("A-1", 9.5m));

Console.WriteLine(repo.Get("A-1"));
// Product { Sku = A-1, Price = 9.5 }
```

  </template>
</CodeSplitter>

The C# half is illustrative: the full generator behind the GIF above lives in [dn7-source-generators](https://github.com/CharlieDigital/dn7-source-generators/).  The Python half is a runnable script: [`runtime_codegen.py`](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/advanced/source_generation_roslyn/runtime_codegen.py).

::: tip Idiomatic Python: reach for generics and `@dataclass` before metaclasses
When a C# developer sees "a repository per entity" they think "generate it".  In Python, `class Repository[T]` (PEP 695 generics) plus one subclass line gets you there with no magic, and `ty` still knows that `repo.get("A-1")` is a `Product | None`.  Use `@dataclass` (or Pydantic's `BaseModel`) for data containers instead of writing a metaclass that manufactures an initializer.
:::

## The Type Checker Can't See Runtime Codegen

This is the biggest practical difference.  A Roslyn generator's output is real source code the compiler (and your IDE) reads.  Python's runtime-generated members are invisible to a static type checker unless the library tells it what to expect:

```python{4,8}
from dataclasses import make_dataclass

# Built at runtime: works, but `ty` can't see its fields
Order = make_dataclass("Order", [("id", int), ("total", float)])
order = Order(1, 42.0)

print(order)  # Order(id=1, total=42.0)
print(order.discount)  # AttributeError at runtime; no `ty` warning
```

Libraries that generate `__init__` solve this with [`@dataclass_transform`](https://peps.python.org/pep-0681/) (PEP 681), which tells the type checker "treat classes decorated with this like dataclasses".  That's how Pydantic, SQLModel, and attrs get proper type checking on constructors they generate at runtime.  If you write your own generating decorator, add `@dataclass_transform()` to it.  If you can, prefer the plain `@dataclass`.

## Roslyn vs Python at a Glance

|Approach|Runs When|Output Visible To Type Checker?|Good For|
|--|--|--|--|
|**Roslyn source generator** (C#)|At build time|Yes (it's real source)|Serialization (`JsonSerializerContext`), regex, logging, DI, mapping|
|**`@dataclass`, `__init_subclass__`, metaclass** (Python)|At import time|Only via `@dataclass_transform`|Data containers, ORMs, validators, registries|
|**`make_dataclass`, `type()`, `exec`** (Python)|At run time|No|Plugins and truly dynamic schemas|

If you do need *real* generated Python source (say, an API client from an OpenAPI document), the Python answer is a code generator that writes `.py` files into your repo and checks them in.  See [the OpenAPI how-to](../how-to/openapi-bindings.md) for that workflow.

## Basics

> 👋🏼 Interested in contributing?  A walk-through of writing your own incremental generator (`IIncrementalGenerator`) is still to come.

In the meantime, `System.Text.Json` ships a source generator you can try today: see the [union `JsonSerializerContext`](./json-serialization.md#unions) example, and [how partial classes fit with generators](../bonus/partial-classes.md#source-generation).
