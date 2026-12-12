# `import` vs `using`

Python imports modules and binds names from them; C# `using` directives bring namespace members or aliases into scope. Both reduce repeated qualification, but an import also loads a Python module and executes its top-level code on the first import. Later imports normally reuse the cached module.

Python's module names follow file and package paths. Use `import` to bind a module or `from ... import` to bind specific names; a package commonly has an `__init__.py` file, although namespace packages can omit it. Import-time execution also makes circular imports tricky: one module may try to access a name in another before that name has been defined.

C# namespaces are logical names rather than physical paths. Several files in different directories can share a `namespace`, and a file can declare a namespace unrelated to its location. A `using` directive does not execute a module; `global using` makes a namespace or alias available across the project, without repeating the directive in every file.

## Basics

<CodeSplitter>
  <template #left>

```python{1-3}
import math
import math as maths
from math import sqrt

print(math.sqrt(9))
print(maths.sqrt(9))
print(sqrt(9))
```

  </template>
  <template #right>

```csharp{1-3}
using System;
using Maths = System.Math;
using static System.Math;

Console.WriteLine(Math.Sqrt(9));
Console.WriteLine(Maths.Sqrt(9));
Console.WriteLine(Sqrt(9));
```

  </template>
</CodeSplitter>

`import math` binds the module name. `from math import sqrt` binds the function in the current module. The alias avoids a name clash or shortens a long name.

C# `using System` makes types in that namespace available by short name. `using static` makes accessible static members available directly. An alias can refer to a namespace or a type.

::: tip `using` also manages resources
C# also uses the `using` statement or declaration to dispose a resource. Python's equivalent is a context manager with `with`, for example `with open("data.txt") as file:`. This is separate from importing names.
:::

C# aliases can also name a tuple type, for example `using Point = (int X, int Y);`. That alias is a compile-time name, not a new runtime type.

## Multi-File

Consider a package with an address and a contact. Python imports the sibling module explicitly. C# files in the same namespace can refer to each other's types without another `using` directive.

<CodeSplitter>
  <template #left>

```python{2,5}
# contact.py
from .address import Address

class Contact:
    def __init__(self, address: Address):
        self.address = address
```

  </template>
  <template #right>

```csharp{2,5}
// Contact.cs
namespace Crm.Models;

class Contact(Address address) {
  public Address Address { get; } = address;
}
```

  </template>
</CodeSplitter>

The Python snippet belongs in a package such as `crm/models/contact.py`, alongside `address.py`. The relative import starts with a dot and resolves from the current package. Run a package entry point with `python -m crm.app` so Python knows its package context.

A C# `Address.cs` file can declare `namespace Crm.Models;` too. A consumer in another namespace can write `using Crm.Models;` and use both types. The directory layout is a convention rather than a language requirement.

::: tip Organize for readers
C# gives you freedom to place related types from different folders in one namespace. A directory structure that makes a type easy to find is helpful. Python's import paths give the filesystem a more direct role in that choice.
:::

### Packages and `__init__.py`

A typical Python layout looks like this:

```text
crm/
  __init__.py
  app.py
  models/
    __init__.py
    address.py
    contact.py
```

An `__init__.py` file makes a regular package and runs when that package is first imported. Python also supports namespace packages without that file, which are useful for packages distributed across multiple locations. For an ordinary application, explicit package files are often easier to follow.

`crm.models.address` identifies the module. `from crm.models.address import Address` binds its `Address` class. Python searches its configured import path, so installing the project in its environment is more reliable than depending on the current directory by accident.

### Absolute and Relative Imports

```python
# Absolute
from crm.models.address import Address

# Relative, inside crm.models
from .address import Address
```

An absolute import states the full package path and is easy to search for. A relative import can be useful within a closely related package. `..` moves to the parent package; it does not mean an arbitrary filesystem path.

::: tip Prefer clear imports
Avoid `from module import *` in application code. Explicit imports show where a name came from and make static analysis and refactoring easier.
:::

### Public Names and `__all__`

A package can re-export selected names from its `__init__.py` to provide a smaller public API:

```python
from .address import Address
from .contact import Contact

__all__ = ["Address", "Contact"]
```

Consumers can then write `from crm.models import Address`. `__all__` also controls which names a wildcard import brings in; it does not make other module attributes private. A leading underscore signals an internal name by convention.

This resembles a barrel module, but every re-export adds an import dependency. Keep the public API deliberate rather than importing the entire application from every package initializer.

## Circular Imports

Python executes module bodies as it loads them. If module A imports B while B imports A, one of them can see the other in a partially initialized state. Move shared types to a third module, or restructure the dependency when practical.

For imports needed only by a type checker, `TYPE_CHECKING` avoids the runtime import:

```python
from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .contact import Contact

def describe(contact: Contact) -> str:
    return contact.name
```

The postponed annotation avoids evaluating `Contact` while defining the function. Code that later resolves annotations at runtime may still need that name available. This pattern is for type-only references, not for a class or function the module actually uses at runtime.

## Ergonomics

C# can reduce repeated directives with `global using`, which applies across a compilation. SDK implicit usings may supply common namespaces too. Python imports are local to each module, so a reader can normally see a module's dependencies at its top.

C# namespaces and assemblies are separate concepts. A namespace can span assemblies, and a project must reference the assembly containing a type before a `using` directive can make it available. Likewise, importing a Python package requires it to be present on the import path.

For [C# file-based apps](https://learn.microsoft.com/en-us/dotnet/core/sdk/file-based-apps), `#:include helper.cs` includes source; `using` only changes name lookup. Python's import executes module initialization once per interpreter under normal import caching, so avoid expensive work and side effects at module scope.

## Run the Examples

The scripts in [`src/python/scripts/basics/import_vs_using/`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/python/scripts/basics/import_vs_using) demonstrate import styles and package layout.

```shell
uv run python src/python/scripts/basics/import_vs_using/import_styles.py
uv run python src/python/scripts/basics/import_vs_using/package_layout.py
```
