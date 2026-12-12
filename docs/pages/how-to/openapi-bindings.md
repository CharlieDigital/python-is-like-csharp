# How Do I Interface with the Backend?

OpenAPI describes an HTTP API as a contract: paths, request and response schemas, and other details a client needs. For a cross-language team, that contract gives a Python client and a C# backend a shared reference instead of two handwritten copies of the same models. It can also feed API documentation and gateway configuration.

ASP.NET Core can generate an OpenAPI document with `Microsoft.AspNetCore.OpenApi`. It uses runtime type and endpoint metadata, including handler parameters and typed results, to build schemas and describe operations; additional metadata may be needed for details that cannot be inferred. [Scalar](https://scalar.com/) can display the document as interactive API documentation.

From that document, [openapi-python-client](https://github.com/openapi-generators/openapi-python-client) can generate a typed Python client, while [datamodel-code-generator](https://github.com/koxudaxi/datamodel-code-generator) can generate Python models. The direction can also be reversed: publish a FastAPI OpenAPI document and generate a C# client from it. Regenerate and review bindings when the contract changes, and test the actual requests and responses against the API.

## FastAPI

FastAPI uses Pydantic models to build an OpenAPI schema. Export it without starting a server:

```python
import json
from pathlib import Path
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Contact(BaseModel):
    name: str

@app.get("/contacts/{contact_id}")
def get_contact(contact_id: int) -> Contact:
    return Contact(name=f"Contact {contact_id}")

if __name__ == "__main__":
    Path("openapi.json").write_text(
        json.dumps(app.openapi(), indent=2), encoding="utf-8"
    )
```

Use [Kubb](https://kubb.dev/) to generate TypeScript clients, or [openapi-python-client](https://github.com/openapi-generators/openapi-python-client) for Python clients. Regenerate and type-check them when the schema changes.

## ASP.NET Core

The [sample project](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/csharp/openapi-api) configures `AddOpenApi`, maps discovered endpoints, and pins OpenAPI 3.1 for client compatibility.  `Microsoft.Extensions.ApiDescription.Server` exports the document during builds, and `GenerateDocumentationFile` turns XML comments (`/// <summary>`) into descriptions in the schema.

```xml{2-4}
<PropertyGroup>
  <GenerateDocumentationFile>true</GenerateDocumentationFile>
  <OpenApiDocumentsDirectory>./openapi</OpenApiDocumentsDirectory>
  <OpenApiGenerateDocumentsOptions>--file-name api-spec --openapi-version OpenApi3_1</OpenApiGenerateDocumentsOptions>
</PropertyGroup>
```

See [ASP.NET Core OpenAPI support](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/openapi/overview?view=aspnetcore-11.0) for setup and options.

## Why a Contract?

A frontend does not need your database models or private fields. It needs the HTTP paths, request bodies, response shapes, and status codes that the server actually exposes. OpenAPI records that boundary in a machine-readable document.

The same document can feed API documentation, client generators, and gateway tooling. It does not replace integration tests: a generated client can still encounter authentication failures, network errors, or behavior that the schema does not describe.

## Define a Contact

FastAPI derives request and response schemas from Pydantic models. The .NET sample uses records for the same boundary. Keep internal fields out of the public response model.

<CodeSplitter>
  <template #left>

```python
from pydantic import BaseModel

class Contact(BaseModel):
    id: int
    first_name: str
    last_name: str

class CreateContactRequest(BaseModel):
    first_name: str
    last_name: str
```

  </template>
  <template #right>

```csharp
public record Contact(
  int Id,
  string FirstName,
  string LastName
);

public record CreateContactRequest(
  string FirstName,
  string LastName
);
```

  </template>
</CodeSplitter>

Field names in the wire format matter. FastAPI uses the model's field names or aliases; ASP.NET Core's web JSON defaults generally use camel case. Pick a convention, inspect the emitted schema, and regenerate clients when it changes.

## Map a Route

A FastAPI route can return a typed model directly. The .NET sample separates route mapping from a handler and returns concrete `TypedResults`, allowing OpenAPI to infer the response shape and status code.

<CodeSplitter>
  <template #left>

```python{1-2}
@app.get("/contacts/{contact_id}")
def get_contact(contact_id: int) -> Contact:
    return Contact(
        id=contact_id,
        first_name="Ada",
        last_name="Lovelace",
    )
```

  </template>
  <template #right>

```csharp{1,6-7,10}
public class ContactsEndpoint : IEndpoint {
  public void MapEndpoints(
    IEndpointRouteBuilder endpoints
  ) {
    var group = endpoints.MapGroup("/contacts");
    group.MapGet("/", ListAsync)
      .WithName("ListContacts");
  }

  private static Ok<List<Contact>> ListAsync(
    ContactsHandler handler
  ) => handler.List();
}
```

  </template>
</CodeSplitter>

These are separate illustrative routes: the Python example retrieves one contact; the sample C# endpoint lists contacts. Return annotations and concrete response types give generators information they cannot infer from an arbitrary dictionary or an untyped result.

::: info Minimal APIs and Controllers
The `IEndpoint` pattern here is for [Minimal APIs](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis?view=aspnetcore-11.0), not Controller APIs. `IEndpointHandler` is just an empty marker interface. Scrutor uses it to discover handlers for dependency injection; it has no endpoint behavior of its own.
:::

The sample scans for `IEndpoint` implementations and registers them as their interfaces. It registers handler classes as themselves, then maps each discovered endpoint after building the app. This keeps HTTP wiring near each feature without putting every route in `Program.cs`.

```csharp{1-3,5}
public interface IEndpoint {
  void MapEndpoints(IEndpointRouteBuilder endpoints);
}

public interface IEndpointHandler { }
```

The sample's `ContactsHandler` owns an in-memory list for demonstration. A real service would usually inject a database-backed dependency. The list is not a persistence strategy.

## Export Without Running a Server

FastAPI constructs the document with `app.openapi()`. Import the app and write the result as JSON. Importing the module must not start a server as a side effect.

<CodeSplitter>
  <template #left>

```python
import json
from pathlib import Path
from my_app import app

Path("openapi.json").write_text(
    json.dumps(app.openapi(), indent=2),
    encoding="utf-8",
)
```

  </template>
  <template #right>

```shell
dotnet build src/csharp/openapi-api
```

  </template>
</CodeSplitter>

Run the Python command from a location where `my_app` is importable. The repository's standalone [export example](https://github.com/CharlieDigital/python-is-like-csharp/blob/main/src/python/scripts/how_to/openapi_bindings/export_openapi.py) provides a concrete app and export. In a production project, import the same app factory or app used by your server.

## Export from a .NET Build

The sample uses `Microsoft.AspNetCore.OpenApi` and `Microsoft.Extensions.ApiDescription.Server` (which writes the JSON document during `dotnet build`), plus Scrutor for the `IEndpoint` / `IEndpointHandler` scanning pattern above.  It disables build-time export in `Release` builds and pins OpenAPI 3.1 so client generators stay compatible.

`GenerateDocumentationFile` emits the XML documentation file so XML summaries and parameter comments flow straight into the schema's descriptions.  The [ASP.NET Core OpenAPI documentation](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/openapi/overview?view=aspnetcore-11.0) covers all configuration options.

## Generate a Python Client

[openapi-python-client](https://github.com/openapi-generators/openapi-python-client) reads the exported schema and creates Python models and endpoint functions:

```shell
uvx openapi-python-client generate --path openapi.json
```

The generated project has its own dependencies and package layout. Follow its README to install it and inspect its generated endpoint functions. Exact function names depend on operation IDs and generator configuration.

Treat generated files as output. Change the API or generator configuration, then regenerate; hand edits are easy to lose. Pin the generator version in your build process and review the generated diff along with the schema change.

## Generate a TypeScript Client

[Kubb](https://kubb.dev/) can generate TypeScript types and fetch clients from the same document. Install its CLI and plugins in the frontend project, and point the configuration at the exported JSON.

```shell
npm install -D kubb @kubb/plugin-ts @kubb/plugin-fetch
```

```typescript
import { defineConfig } from "kubb";
import { pluginTs } from "@kubb/plugin-ts";
import { pluginFetch } from "@kubb/plugin-fetch";

export default defineConfig({
  input: "./src/api/api-spec.json",
  output: { path: "./src/api/generated", clean: true },
  plugins: [pluginTs(), pluginFetch()],
});
```

Run `npx kubb generate` from the frontend project. Check the generated API before writing imports: names and signatures depend on the schema and installed plugin versions. The sample uses `.WithName("ListContacts")` and `.WithName("CreateContact")` to provide stable operation names.

::: tip Regenerate in CI
Export the schema, regenerate the client with pinned generator versions, and run `ty` (or `tsc`) on the consumer in CI.  Breaking backend changes surface immediately as type errors at every affected call site.  See the [FastAPI OpenAPI guide](https://fastapi.tiangolo.com/how-to/extending-openapi/) when you need to customize the emitted schema beyond defaults.
:::
