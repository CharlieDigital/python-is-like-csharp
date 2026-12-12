from typing import Annotated

from litestar import Controller, Litestar, get, post
from litestar.connection import ASGIConnection
from litestar.datastructures import MutableScopeHeaders
from litestar.di import NamedDependency, Provide
from litestar.enums import ScopeType
from litestar.exceptions import NotAuthorizedException
from litestar.handlers.base import BaseRouteHandler
from litestar.middleware import ASGIMiddleware
from litestar.openapi import OpenAPIConfig
from litestar.openapi.plugins import ScalarRenderPlugin
from litestar.params import FromPath, FromQuery, JSONBody
from litestar.types import ASGIApp, Message, Receive, Scope, Send
from pydantic import BaseModel, EmailStr, Field

# ---------- Services ----------


class AppService:
    def get_hello(self) -> str:
        return "Hello, World!"


# ---------- Models ----------


class IncrementResult(BaseModel):
    count: int


class Candidate(BaseModel):
    email: EmailStr
    yoe: Annotated[int, Field(ge=0, le=50)]


# ---------- Guard (like a .NET authorization filter) ----------


def admin_guard(connection: ASGIConnection, _: BaseRouteHandler) -> None:
    if connection.headers.get("x-role") != "admin":
        raise NotAuthorizedException("Admins only")


# ---------- Middleware ----------


class ServerHeaderMiddleware(ASGIMiddleware):
    scopes = (ScopeType.HTTP,)

    async def handle(
        self, scope: Scope, receive: Receive, send: Send, next_app: ASGIApp
    ) -> None:
        async def send_with_header(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableScopeHeaders.from_message(message)
                headers["X-Server"] = "litestar"
            await send(message)

        await next_app(scope, receive, send_with_header)


# ---------- Controller ----------


class AppController(Controller):
    path = "/app"
    tags = ["App"]
    # Constructor injection happens through the handler's parameter names
    dependencies = {"app_service": Provide(AppService, sync_to_thread=False)}

    @get("/")
    async def get_hello(self, app_service: NamedDependency[AppService]) -> str:
        return app_service.get_hello()

    @get("/increment/{count:int}")
    async def increment(
        self, count: FromPath[int], by: FromQuery[int] = 1
    ) -> IncrementResult:
        return IncrementResult(count=count + by)

    @get("/admin", guards=[admin_guard])
    async def admin(self) -> dict[str, str]:
        return {"message": "Welcome, admin"}

    @post("/candidates")
    async def create_candidate(self, data: JSONBody[Candidate]) -> Candidate:
        return data


# ---------- App ----------

app = Litestar(
    route_handlers=[AppController],
    middleware=[ServerHeaderMiddleware()],
    openapi_config=OpenAPIConfig(
        title="litestar-app",
        version="1.0.0",
        render_plugins=[ScalarRenderPlugin()],
    ),
)
