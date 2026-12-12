# Partial Classes

C# `partial` lets several declarations contribute to one compiled class. I most often see it when generated code needs to share a type with handwritten code. The compiler combines the declarations; there is only one runtime type.

Python has no partial classes. A second class declaration with the same name creates a *new* class and rebinds the name. It does not add methods to the first class.

::: tip Idiomatic Python: composition or a mixin
For independent behavior, pass a collaborator to the object that needs it. For a small reusable method shared across classes, a mixin can be a useful fit. Neither requires pretending that two Python class statements are one class.

```python
class GreetingMixin:
    def greet(self) -> str:
        return "Hello!"

class Candidate(GreetingMixin):
    pass
```
:::

## One Class, Several Declarations

The repository sample splits a `UserRepository` across declarations. They can live in separate files, but must be part of the same compilation and namespace. Each declaration uses `partial`.

<CodeSplitter>
  <template #left>

```python
class UserRepository:
    def read_all(self) -> list[str]:
        return []

    def delete(self, user_id: str) -> None:
        print(f"Deleting {user_id}")
```

  </template>
  <template #right>

```csharp
partial class UserRepository {
  string[] ReadAll() => [];
}

partial class UserRepository {
  void Delete(string id) {
    Console.WriteLine(id);
  }
}
```

  </template>
</CodeSplitter>

The C# pieces share private members because they become one class. Python's methods above live in one class body; splitting that body into another file requires a different design.

## Partial Methods

The C# sample also declares and implements a partial method in separate declarations. The declaration and implementation must match. Rules for accessibility and implementations depend on the method signature; see [partial members](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/keywords/partial-member).

```csharp
partial class UserRepository {
  partial void Delete(string id);
}

partial class UserRepository {
  partial void Delete(string id) {
    // Actual implementation here
  }
}
```

This is a compile-time feature, not a plugin system. A partial method does not create a runtime extension point by itself.

## Composition

Let's give a repository a separate audit collaborator. The relationship is explicit in its constructor, and tests can supply another implementation.

<CodeSplitter>
  <template #left>

```python
from typing import Protocol

class Audit(Protocol):
    def record(self, message: str) -> None: ...

class Repository:
    def __init__(self, audit: Audit) -> None:
        self.audit = audit

    def delete(self, user_id: str) -> None:
        self.audit.record(user_id)
```

  </template>
  <template #right>

```csharp
interface IAudit {
  void Record(string message);
}

class Repository(IAudit audit) {
  public void Delete(string id) {
    audit.Record(id);
  }
}
```

  </template>
</CodeSplitter>

A Python protocol describes the operations a collaborator must support. C# uses an interface here. Both approaches make the dependency visible, unlike a method silently added by a generated partial declaration.

## Source Generators

Roslyn source generators run during compilation and can add C# source to the compilation. A common arrangement is a handwritten `partial` declaration plus generated members. The generator does not edit the original file.

`System.Text.Json` uses this pattern for a serialization context:

```csharp
using System.Text.Json.Serialization;

record Car(int Seats);

[JsonSerializable(typeof(Car))]
partial class VehicleContext : JsonSerializerContext;
```

The generated context supplies serialization metadata for `Car`. See [JSON Serialization](../advanced/json-serialization.md) for a fuller example. Generated code and handwritten code can access the same private members of their shared partial class, so review the generator and its output as part of the project.

Python code generation usually produces a module that other modules import. Keep custom behavior in a separate module or wrapper so regeneration does not overwrite it. Small standalone functions are another good option when no shared object state is needed.

## Mixins and Method Resolution

A mixin is an ordinary Python base class. Python searches base classes in method resolution order, so two mixins with the same method name can produce a surprising result. Keep mixins focused and inspect `Candidate.__mro__` when inheritance becomes difficult to follow.

Composition is often easier when behavior needs its own state or dependencies. A mixin is useful when several unrelated classes need the same small operation and share its assumptions.

## Run the Examples

The [C# file-based app](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/csharp/fileapps/bonus/partial-classes/partial-user-repository.cs) shows four partial declarations of `UserRepository`. The Python examples show [mixins and composition](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/bonus/partial_classes/mixins_and_composition.py) and generated versus handwritten code.

```shell
uv run python src/python/scripts/bonus/partial_classes/mixins_and_composition.py
dotnet run src/csharp/fileapps/bonus/partial-classes/partial-user-repository.cs
```
