# Litestar vs ASP.NET Core Controller API

[**Litestar**](https://litestar.dev/) is a structured ASGI framework for Python APIs. Its class-based `Controller`s group decorated route handlers, while built-in dependency injection, guards, and middleware give applications places to put shared behavior. Litestar generates OpenAPI documentation and supports Scalar for browsing it; request and response models can use Pydantic or `msgspec`.

[**ASP.NET Core Controller APIs**](https://learn.microsoft.com/en-us/aspnet/core/web-api/) organize C# actions into convention-driven MVC controllers. The framework supplies dependency injection with transient, scoped, and singleton lifetimes, and can generate OpenAPI documents from endpoint metadata when configured. Kestrel handles requests through a multi-threaded, asynchronous pipeline designed for high throughput.

Both frameworks bind request data, resolve dependencies, and describe endpoints, but their runtime models differ. A Python decorator executes when its class is defined; a C# attribute supplies metadata that ASP.NET Core reads when it builds the endpoint pipeline. Litestar runs on an ASGI server such as Uvicorn, while ASP.NET Core commonly uses Kestrel. Each stack can share validation and authorization rules across related routes.

::: tip If your team uses class-based controllers
The mental model transfers readily: group related routes in a controller and move shared services into injected dependencies. Check the details of dependency lifetimes and request handling when translating between the two frameworks.
:::

::: tip Source code
See [`litestar-app`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/python/litestar-app/) and [`webapi-controllers`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/csharp/webapi-controllers/).  A few C# snippets extend the minimal controller project to show matching validation, authorization, and middleware features side by side.
:::

## Create the Application

Litestar receives a list of route handlers. ASP.NET Core registers controller services and maps controllers after it builds the app.

<CodeSplitter>
  <template #left>

```python
from litestar import Litestar

app = Litestar(
    route_handlers=[AppController],
)
```

  </template>
  <template #right>

```csharp
var builder = WebApplication.CreateBuilder(args);
builder.Services.AddControllers();

var app = builder.Build();
app.MapControllers();
app.Run();
```

  </template>
</CodeSplitter>

Run the Python app with `uv run uvicorn app:app --reload` from `src/python/litestar-app`. From the repository root, run `dotnet run --project src/csharp/webapi-controllers`. The checked-in Python container listens on port 3006.

Uvicorn hosts the ASGI app. The C# application uses ASP.NET Core's host and Kestrel. Both examples are deliberately small; production configuration also needs logging, health checks, and deployment-specific settings.

## Controllers and Routes

The Python app sets the controller path to `/app`. The C# app uses `[Route("[controller]")]`, which derives the route from the controller name. The methods below call their respective services.

<CodeSplitter>
  <template #left>

```python{4-5,7,10}
from litestar import Controller, get
from litestar.di import NamedDependency

class AppController(Controller):
    path = "/app"

    @get("/")
    async def get_hello(
        self,
        app_service: NamedDependency[AppService],
    ) -> str:
        return app_service.get_hello()
```

  </template>
  <template #right>

```csharp{1-5,6}
[ApiController]
[Route("[controller]")]
public class AppController(
  AppService appService
) : ControllerBase {
  [HttpGet]
  public string GetHello() =>
    appService.GetHello();
}
```

  </template>
</CodeSplitter>

The Litestar controller instance is managed by the framework. The C# controller also receives a logger in the repository; it is omitted here to keep the comparison focused on the service.

::: tip Idiomatic Python
A Litestar controller is useful when routes share a path or configuration. For a few unrelated handlers, module-level decorated functions are perfectly reasonable Python. You do not need a class just to imitate a C# controller.
:::

### Path and Query Values

The Python route declares an integer path converter and a query parameter with a default. `FromPath` and `FromQuery` make those sources explicit.

<CodeSplitter>
  <template #left>

```python
@get("/increment/{count:int}")
async def increment(
    self,
    count: FromPath[int],
    by: FromQuery[int] = 1,
) -> IncrementResult:
    return IncrementResult(count=count + by)
```

  </template>
  <template #right>

```csharp
[HttpGet("increment/{count}")]
public string Increment(int count) =>
  $"You added: ${count}";
```

  </template>
</CodeSplitter>

The repository's C# action returns a string and does not implement the Python action's `by` parameter. This is a route-binding comparison, not a claim that the two endpoints return the same body. If clients need identical behavior, implement and test the same contract on both sides.

Litestar's `IncrementResult` is a Pydantic model with a `count` field. Both frameworks return a client error when binding fails, but routing constraints and error response shapes differ.

## Dependency Injection

Litestar's `Provide` associates a dependency with a name. The handler asks for that name and type. ASP.NET Core registers a service by type and resolves the controller constructor parameter.

<CodeSplitter>
  <template #left>

```python{5-9}
from litestar.di import Provide

class AppController(Controller):
    path = "/app"
    dependencies = {
        "app_service": Provide(
            AppService, sync_to_thread=False
        )
    }
```

  </template>
  <template #right>

```csharp{1}
builder.Services.AddScoped<AppService>();
builder.Services.AddControllers();

// AppController's constructor receives
// an AppService from the container.
```

  </template>
</CodeSplitter>

The provider name must match the handler parameter. `NamedDependency[AppService]` makes that relationship visible to the type checker and framework. The example creates a simple stateless service; a database session needs a defined lifetime and cleanup.

ASP.NET Core's scoped registration creates one service per request scope. Litestar providers and cleanup can be configured at different application levels. Do not assume the lifetimes are identical just because both examples inject a service.

## Request Bodies

The companion Litestar app accepts a Pydantic v2 model. The handler's `data` parameter is marked as a JSON body and the validated model is returned.

<CodeSplitter>
  <template #left>

```python
class Candidate(BaseModel):
    email: EmailStr
    yoe: Annotated[
        int, Field(ge=0, le=50)
    ]

@post("/candidates")
async def create_candidate(
    self, data: JSONBody[Candidate]
) -> Candidate:
    return data
```

  </template>
  <template #right>

```csharp
public record Candidate(
  [property: EmailAddress] string Email,
  [property: Range(0, 50)] int Yoe
);

[HttpPost("candidates")]
public ActionResult<Candidate> Create(
  [FromBody] Candidate candidate
) => candidate;
```

  </template>
</CodeSplitter>

The C# action is an illustrative extension, not part of `webapi-controllers`. With `[ApiController]`, model binding and validation run before the action and can return a 400 response. Litestar validates the Pydantic input as part of request handling. Test the error body and status for your framework and version rather than assuming the two match.

Pydantic's `EmailStr` needs its email validation dependency. Decide how strict input conversion should be before publishing the schema: accepting `"3"` as a number can be helpful for one client and surprising for another.

## Guards and Authorization

The example guard reads `x-role` and raises `NotAuthorizedException` unless its value is `admin`. A Litestar guard runs before the protected handler. ASP.NET Core commonly uses authorization policies and `[Authorize]`.

<CodeSplitter>
  <template #left>

```python{11}
def admin_guard(
    connection: ASGIConnection,
    _: BaseRouteHandler,
) -> None:
    role = connection.headers.get("x-role")
    if role != "admin":
        raise NotAuthorizedException(
            "Admins only"
        )

@get("/admin", guards=[admin_guard])
async def admin(self) -> dict[str, str]:
    return {"message": "Welcome, admin"}
```

  </template>
  <template #right>

```csharp{1}
[Authorize(Policy = "Admin")]
[HttpGet("admin")]
public IActionResult Admin() =>
  Ok(new { message = "Welcome, admin" });
```

  </template>
</CodeSplitter>

The C# excerpt requires authentication, authorization services, a policy, and middleware. It is not implemented by the sample controller. The Python header guard is a demonstration, not authentication: a client can send any header value. In a deployed service, authenticate the caller and authorize against trusted identity claims.

## Middleware

Middleware surrounds request processing and can inspect or change HTTP messages. The Litestar app adds an `X-Server` header when the ASGI response starts. The following ASP.NET Core fragment shows the comparable response-header hook.

<CodeSplitter>
  <template #left>

```python
async def send_with_header(
    message: Message,
) -> None:
    if message["type"] == "http.response.start":
        headers = (
            MutableScopeHeaders.from_message(
                message
            )
        )
        headers["X-Server"] = "litestar"
    await send(message)
```

  </template>
  <template #right>

```csharp
app.Use(async (context, next) => {
  context.Response.OnStarting(() => {
    context.Response.Headers["X-Server"] =
      "aspnet";
    return Task.CompletedTask;
  });
  await next(context);
});
```

  </template>
</CodeSplitter>

The Python excerpt is inside `ServerHeaderMiddleware.handle`; the complete class forwards messages to the next ASGI app. Middleware ordering matters, especially for errors, authentication, and headers. Register and test the pipeline in the order your app requires.

## OpenAPI and Scalar

Litestar produces an OpenAPI document from handlers and their types. The repository configures its built-in Scalar render plugin. ASP.NET Core can expose an OpenAPI document and use the Scalar package for an interactive reference.

<CodeSplitter>
  <template #left>

```python
openapi_config = OpenAPIConfig(
    title="litestar-app",
    version="1.0.0",
    render_plugins=[ScalarRenderPlugin()],
)

app = Litestar(
    route_handlers=[AppController],
    openapi_config=openapi_config,
)
```

  </template>
  <template #right>

```csharp
builder.Services.AddOpenApi();
// After builder.Build():
app.MapOpenApi();
app.MapScalarApiReference();
```

  </template>
</CodeSplitter>

The C# setup above is an extension to the controller app and needs the Scalar package; the Carter companion already uses this arrangement. Document error responses and authorization requirements, not only successful response types.

## Tests

The Litestar companion uses a test client and checks routes, validation, guards, middleware, and its OpenAPI schema. Run it from the repository root:

```shell
uv run pytest src/python/litestar-app
```

A test client exercises the app without a listening socket. Override external services or supply a test provider when a handler depends on a database or remote API. Test unauthorized and malformed requests along with the happy path.

ASP.NET Core integration tests can use `WebApplicationFactory` to host the pipeline in process. Replace registrations in the test host when a service should be a fake, and keep one test against a real database if SQL behavior matters.

::: tip Django and Django Ninja
If a team wants an integrated ORM and admin site, consider Django. Django Ninja adds typed API endpoints on top of Django. Litestar does not require Django's ORM or admin, so compare the whole application stack rather than only the route syntax.
:::

## Performance (HttpArena)

[![HttpArena Litestar vs Carter](/assets/http-arena-litestar-vs-carter.png)](https://http-arena.com/compare/all/#litestar-vs-carter)

In the [HttpArena](https://http-arena.com/compare/all/#litestar-vs-carter) HTTP/1.1 snapshot (captured **2026-12-11**), Litestar scores **947** composite versus **2,192** for Carter (and Django scores 115, Flask 170).  Litestar beats FastAPI on every throughput test, but .NET still leads by roughly 3x to 4x on throughput and uses a fraction of the RAM:

| Scenario | Litestar req/s | Carter req/s |
| --- | ---: | ---: |
| Baseline, 4096 | 316,185 | **1,307,998** |
| Limited connections, 4096 | 290,401 | **458,353** |
| Async, 32000 | 276,687 | **1,147,837** |
| JSON compression, 4096 | 134,515 | **392,542** |
| JSON compression, 16384 | 132,367 | **402,179** |
| JSON over TLS, 4096 | 218,456 | **534,622** |

| Latency-10K, 1024 | Litestar | Carter |
| --- | ---: | ---: |
| Requests/s | 9,982 | 9,979 |
| Mean latency (µs) | 311.0 | **108.3** |
| Tail latency p99 (µs) | 547 | **118** |
| Memory | 4.4 GiB | ***145 MiB*** |

Carter is a Minimal API wrapper on Kestrel (HttpArena does not list a separate MVC Controllers entry, though controllers run on the same Kestrel host with a modest routing overhead).  Check the [live benchmark](https://http-arena.com/compare/all/#litestar-vs-carter) for the latest run, and always profile your real database-backed endpoints.

## Packaging

The companion Dockerfile in `src/python/litestar-app/Dockerfile` keeps things minimal in one stage.  For production, here is a multi-stage `uv` build:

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
EXPOSE 3006
CMD ["uvicorn", "app:app", \
     "--host", "0.0.0.0", \
     "--port", "3006"]
```

  </template>
  <template #right>

```dockerfile
FROM mcr.microsoft.com/dotnet/sdk:11.0 AS build
WORKDIR /src
COPY . .
RUN dotnet publish webapi-controllers.csproj \
    -c Release -o /out

FROM mcr.microsoft.com/dotnet/aspnet:11.0
WORKDIR /app
COPY --from=build /out .
EXPOSE 8080
ENTRYPOINT ["dotnet", "webapi-controllers.dll"]
```

  </template>
</CodeSplitter>

::: info Image versions
Consult the [official release information](https://learn.microsoft.com/en-us/dotnet/core/whats-new/dotnet-11/overview) and pin the image version used in deployment.
:::

For both images, pin dependencies and base images and inject secrets at runtime. A copied Python virtual environment must match the Python version and system libraries in the final image.
