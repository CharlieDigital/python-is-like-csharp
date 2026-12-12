# FastAPI vs ASP.NET Core Minimal API

**FastAPI** and **ASP.NET Core Minimal APIs** both let you start with a function and an HTTP route. FastAPI builds on [Starlette](https://www.starlette.io/) and [Pydantic v2](https://docs.pydantic.dev/latest/) and runs as an ASGI application on a server such as [Uvicorn](https://www.uvicorn.org/). Python type hints and Pydantic models drive request parsing, validation, and automatic OpenAPI documentation.

Async handlers can serve other requests while waiting on network or database I/O. CPU-bound Python work has different limits: on a standard GIL-enabled CPython build, Python threads do not run Python bytecode in parallel. Multiple Uvicorn workers, or Uvicorn workers managed by Gunicorn, use separate processes to scale across CPU cores. Blocking work still needs care inside async handlers.

**Minimal APIs**, introduced in .NET 6, use C# handler parameters for binding and run on ASP.NET Core's asynchronous pipeline, typically hosted by the multi-threaded Kestrel server. The platform includes dependency injection, authentication, authorization, and rate-limiting middleware, plus OpenAPI document generation when configured. These features still need appropriate registration and configuration.

Both approaches suit small services, and both can grow beyond a single route file. For more structure around Minimal API endpoints, explore [Carter](https://github.com/CarterCommunity/Carter) or [FastEndpoints](https://fast-endpoints.com/). The examples compare validation, dependency lifetimes, and route organization using the companion apps.

::: tip Source code
See [`fastapi-app`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/python/fastapi-app/) and [`webapi-carter`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/csharp/webapi-carter/). The separate [`webapi-minimal`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/csharp/webapi-minimal/) project contains the stock Minimal API example. Some snippets below are shortened or extend those apps to illustrate a feature.
:::

## Start an App

FastAPI is an ASGI application. Uvicorn is the ASGI server that accepts connections and runs it. ASP.NET Core hosts the application with Kestrel; `WebApplication` configures the server and the request pipeline.

<CodeSplitter>
  <template #left>

```python
# app.py
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

app = FastAPI(title="fastapi-app")

@app.get("/", response_class=PlainTextResponse)
def hello() -> str:
    return "Hello, World!"
```

  </template>
  <template #right>

```csharp
var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

app.MapGet("/", () => "Hello, World!");

app.Run();
```

  </template>
</CodeSplitter>

In the repository, the C# example above is in `webapi-carter/Program.cs`. Run `uv run uvicorn app:app --reload` from the FastAPI app directory. Run `dotnet run --project src/csharp/webapi-carter` from the repository root.

The `app:app` argument names a module and the object inside it. Reload is convenient locally; use a production server configuration without reload in deployment. The Python container listens on port 3005.

### Paths and Queries

Both frameworks infer where a simple value comes from. A name in the route is a path parameter; `by` comes from the query string and defaults to one.

<CodeSplitter>
  <template #left>

```python
from pydantic import BaseModel

class IncrementResult(BaseModel):
    count: int

@app.get("/increment/{count}")
def increment(
    count: int, by: int = 1
) -> IncrementResult:
    return IncrementResult(count=count + by)
```

  </template>
  <template #right>

```csharp
app.MapGet("/increment/{count:int}",
  (int count, int by = 1) =>
    TypedResults.Ok(
      new IncrementResult(count + by)
    )
);

public record IncrementResult(int Count);
```

  </template>
</CodeSplitter>

`GET /increment/5?by=10` returns a count of 15 in each app. FastAPI reports a validation error for a non-integer path value. The C# `:int` route constraint can instead prevent a match, resulting in a 404. Test clients should not assume these failures have identical status codes.

## Request Models and Validation

Pydantic validates the request body before the handler runs. The Carter app uses data annotations and registers `AddValidation()` on its service collection. The names of JSON properties use each framework's default serialization settings.

<CodeSplitter>
  <template #left>

```python{4-8}
from typing import Annotated
from pydantic import BaseModel, EmailStr, Field

class Candidate(BaseModel):
    email: EmailStr
    yoe: Annotated[
        int, Field(ge=0, le=50)
    ]
```

  </template>
  <template #right>

```csharp{3-6,8}
using System.ComponentModel.DataAnnotations;

public record Candidate(
  [property: EmailAddress] string Email,
  [property: Range(0, 50)] int Yoe
);

builder.Services.AddValidation();
```

  </template>
</CodeSplitter>

A malformed FastAPI body produces HTTP 422 with a `detail` array, one entry per invalid field.  If you validate a body inside a router dependency *and* declare it again on the handler, FastAPI validates it twice -- accept the parsed model once and pass it through the dependency instead.

`EmailStr` requires the email validation package. Pydantic can coerce inputs by default, so choose strict types or configuration when the API contract must reject a string such as `"3"` for an integer.

The Minimal API validation response and status code have their own contract. Do not assume its problem details have the same shape as Pydantic's errors. Document and test the wire format your clients consume.

### Business Rules

Syntactic validation and an external uniqueness check are different jobs. The companion FastAPI app checks the reserved email in a dependency and returns a conflict from an exception handler. The Carter module performs the same demonstration in an endpoint filter.

<CodeSplitter>
  <template #left>

```python
class EmailTakenError(Exception):
    pass

async def unique_candidate(
    candidate: Candidate,
) -> Candidate:
    if candidate.email == "ada@example.com":
        raise EmailTakenError
    return candidate
```

  </template>
  <template #right>

```csharp
if (candidate.Email == "ada@example.com") {
  return TypedResults.Conflict(
    new ErrorResponse(
      "Email is already taken."
    )
  );
}
```

  </template>
</CodeSplitter>

The C# excerpt is the condition from the Carter filter, with its candidate argument named for readability. In a real system, a database uniqueness constraint is still necessary: two requests can pass a preliminary check at the same time.

ASP.NET Core also provides asynchronous validation support through `AsyncValidationAttribute`; consult the [Microsoft validation documentation](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/validation?view=aspnetcore-11.0) for supported versions and registration. Keep I/O-bound business checks explicit when a conflict response is more meaningful than a validation response.

## Dependencies

FastAPI resolves dependencies from `Depends`. A provider can create a value, return an existing service, or use `yield` to release a resource after the request. ASP.NET Core resolves registered services by type.

<CodeSplitter>
  <template #left>

```python{9-11}
from typing import Annotated
from fastapi import Depends

_formatter = CandidateFormatter()

def get_formatter() -> CandidateFormatter:
    return _formatter

FormatterDep = Annotated[
    CandidateFormatter, Depends(get_formatter)
]
```

  </template>
  <template #right>

```csharp{1-3,6}
builder.Services.AddSingleton<
  CandidateFormatter
>();

app.MapGet("/example",
  (CandidateFormatter formatter) =>
    TypedResults.Ok()
);
```

  </template>
</CodeSplitter>

The Python app holds one module-level formatter and returns it from the provider. The C# registration is a singleton. Neither choice makes mutable state safe by itself. Prefer a request-scoped database session or context for database work, and do not share it across concurrent requests.

FastAPI caches a dependency result within a request by default. That cache is not an application-wide singleton. For tests, `app.dependency_overrides` can replace a provider; clear the override after the test so it cannot leak into another test.

## Group Routes

`APIRouter` groups related handlers, tags, and dependencies. Carter's `ICarterModule` groups Minimal API registrations into a class. Carter is a package, not a built-in ASP.NET Core requirement.

<CodeSplitter>
  <template #left>

```python{3-9,11}
from fastapi import APIRouter, Depends

candidates = APIRouter(
    prefix="/candidates",
    tags=["Candidates"],
    dependencies=[
        Depends(set_module_header)
    ],
)

app.include_router(candidates)
```

  </template>
  <template #right>

```csharp{1,4,7-8}
builder.Services.AddCarter();

// After builder.Build():
app.MapCarter();

// Inside CandidatesModule.AddRoutes:
var group = app.MapGroup("/candidates")
  .WithTags("Candidates");
```

  </template>
</CodeSplitter>

The router dependency sets an `X-Module` header in the Python app. The Carter group uses an endpoint filter for that header and the email check. Error paths need attention: the Python exception handler sets the header on its own 409 response.

::: tip Idiomatic Python
Use a router and small dependency functions for shared request behavior. There is no need to imitate a C# module class if grouping functions in a Python module already makes ownership clear.
:::

## Responses and OpenAPI

The candidate handler returns a `CandidateResponse` with HTTP 201. FastAPI uses the return type for serialization and schema generation. Carter's handler returns `TypedResults.Created`, which carries the result type and a location.

<CodeSplitter>
  <template #left>

```python
@candidates.post("", status_code=201)
def create_candidate(
    candidate: UniqueCandidate,
    formatter: FormatterDep,
) -> CandidateResponse:
    return formatter.format(candidate)
```

  </template>
  <template #right>

```csharp
group.MapPost("/",
  (Candidate c, CandidateFormatter f) =>
    TypedResults.Created(
      "/candidates", f.Format(c)
    )
);
```

  </template>
</CodeSplitter>

FastAPI publishes `/openapi.json` and Swagger UI at `/docs` by default. The example also serves Scalar at `/scalar` using a CDN. The Carter app registers OpenAPI and maps Scalar with `MapScalarApiReference()`.

Treat API documentation as part of the contract: check status codes and error schemas as well as the happy path.  Notice the C# `TypedResults.Created` helper also sets a `Location` header automatically.

## Testing

A test client can send requests without opening a network port. This makes validation, routing, and response serialization cheap to exercise together.

<CodeSplitter>
  <template #left>

```python
def test_create_candidate(client):
    response = client.post(
        "/candidates",
        json={
            "email": "alan@example.com",
            "yoe": 3,
        },
    )
    assert response.status_code == 201
```

  </template>
  <template #right>

```csharp
// With a configured test host:
var response = await client.PostAsJsonAsync(
  "/candidates",
  new { Email = "alan@example.com", Yoe = 3 }
);
Assert.Equal(HttpStatusCode.Created,
  response.StatusCode);
```

  </template>
</CodeSplitter>

The Python test uses a `TestClient` fixture (`uv run pytest src/python/fastapi-app`).  On the C# side, `WebApplicationFactory<Program>` hosts the same pipeline in-memory for integration tests.  Always exercise the 409 and invalid-body paths alongside the happy path.

## Performance (HttpArena)

[![HttpArena FastAPI vs ASP.NET Minimal](/assets/http-arena-fastapi-vs-minimal.png)](https://http-arena.com/compare/all/#fastapi-vs-aspnet-minimal)

Here is the [HttpArena](https://http-arena.com/compare/all/#fastapi-vs-aspnet-minimal) HTTP/1.1 snapshot (captured **2026-12-11**).  ASP.NET Minimal scores **2,384** composite versus **848** for FastAPI and takes all 11 measured categories.  Take synthetic benchmarks with a grain of salt (they measure HTTP framework overhead, not your database), but the CPU and memory gap at steady load is real:

| Scenario | FastAPI req/s | ASP.NET Minimal req/s |
| --- | ---: | ---: |
| Baseline, 4096 | 298,664 | **1,160,021** |
| Limited connections, 4096 | 273,929 | **455,028** |
| Async, 32000 | 190,420 | **944,802** |
| JSON compression, 4096 | 101,178 | **326,688** |
| JSON compression, 16384 | 98,959 | **326,851** |
| JSON over TLS, 4096 | 133,489 | **475,071** |

| Latency-10K, 1024 | FastAPI | ASP.NET Minimal |
| --- | ---: | ---: |
| Requests/s | 9,982 | 9,982 |
| Mean latency (µs) | 331.9 | **122.9** |
| Tail latency p99 (µs) | 590 | **130** |
| Memory | 4.9 GiB | ***164 MiB*** |

Carter lands in the same ballpark (**2,192** composite, ***145 MiB*** at Latency-10K) because it runs on the same Kestrel pipeline.  FastAPI scales across cores by spawning one worker process per core (multiplying interpreter memory), while ASP.NET Core handles all cores in one process.  Check the [live comparison](https://http-arena.com/compare/all/#fastapi-vs-aspnet-minimal) for the latest run.

## Packaging

The companion Dockerfile in `src/python/fastapi-app/Dockerfile` keeps things minimal in one stage.  For production, a multi-stage `uv` build keeps the image lean and reproducible:

The C# example uses SDK and ASP.NET runtime stages.

<CodeSplitter>
  <template #left>

```dockerfile
FROM ghcr.io/astral-sh/uv:latest AS uv
FROM python:3.15-slim AS build
COPY --from=uv /uv /uvx /bin/
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev \
    --no-install-project
COPY app.py ./

FROM python:3.15-slim
WORKDIR /app
COPY --from=build /app /app
ENV PATH="/app/.venv/bin:$PATH"
EXPOSE 3005
CMD ["uvicorn", "app:app", \
     "--host", "0.0.0.0", \
     "--port", "3005"]
```

  </template>
  <template #right>

```dockerfile
FROM mcr.microsoft.com/dotnet/sdk:11.0 AS build
WORKDIR /src
COPY . .
RUN dotnet publish webapi-carter.csproj \
    -c Release -o /out

FROM mcr.microsoft.com/dotnet/aspnet:11.0
WORKDIR /app
COPY --from=build /out .
EXPOSE 8080
ENTRYPOINT ["dotnet", "webapi-carter.dll"]
```

  </template>
</CodeSplitter>

::: info Image versions
See the [official .NET release information](https://learn.microsoft.com/en-us/dotnet/core/whats-new/dotnet-11/overview) and pin images to the version your deployment supports.
:::

For either image, pin dependencies and base images, configure secrets outside the image, and test the exact artifact you plan to deploy. The Python example's virtual environment and runtime stage must use compatible Python versions and system libraries.
