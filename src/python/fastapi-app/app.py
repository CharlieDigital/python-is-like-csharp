import socket
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Request, Response
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse
from pydantic import BaseModel, EmailStr, Field

# ---------- Models (the Pydantic equivalent of records + DataAnnotations) ----------


class Candidate(BaseModel):
    email: EmailStr
    yoe: Annotated[int, Field(ge=0, le=50)]


class CandidateResponse(BaseModel):
    email: str
    yoe: int
    label: str


class IncrementResult(BaseModel):
    count: int


class HealthStatus(BaseModel):
    """Health status of the server."""

    now: datetime = Field(description="Current UTC timestamp.")
    server_name: str = Field(description="Host machine name.")


# ---------- Services (plain classes, wired with Depends) ----------


class HealthService:
    def get_status(self) -> HealthStatus:
        return HealthStatus(now=datetime.now(UTC), server_name=socket.gethostname())


class CandidateFormatter:
    def format(self, c: Candidate) -> CandidateResponse:
        return CandidateResponse(
            email=c.email, yoe=c.yoe, label=f"{c.email} ({c.yoe} years)"
        )


# Dependency providers: FastAPI calls these for each request.
# `lru_cache`-style singletons are one module-level instance.
_health_service = HealthService()
_candidate_formatter = CandidateFormatter()


def get_health_service() -> HealthService:
    return _health_service


def get_formatter() -> CandidateFormatter:
    return _candidate_formatter


# ---------- Candidates module (the Carter module equivalent) ----------


class EmailTakenError(Exception):
    pass


async def set_module_header(response: Response) -> None:
    """Router-level dependency: runs before every handler in this router."""
    response.headers["X-Module"] = "candidates"


async def unique_candidate(candidate: Candidate) -> Candidate:
    """Parses the body (422 if invalid), then applies the business rule."""
    if candidate.email == "ada@example.com":
        raise EmailTakenError
    return candidate


UniqueCandidate = Annotated[Candidate, Depends(unique_candidate)]
FormatterDep = Annotated[CandidateFormatter, Depends(get_formatter)]

candidates = APIRouter(
    prefix="/candidates",
    tags=["Candidates"],
    dependencies=[Depends(set_module_header)],
)


@candidates.post("", status_code=201)
def create_candidate(
    candidate: UniqueCandidate, formatter: FormatterDep
) -> CandidateResponse:
    return formatter.format(candidate)


# ---------- Health module ----------

health = APIRouter(tags=["Health"])


@health.get("/health", summary="Health Status")
def get_health(
    service: Annotated[HealthService, Depends(get_health_service)],
) -> HealthStatus:
    return service.get_status()


# ---------- App ----------

app = FastAPI(title="fastapi-app")


@app.exception_handler(EmailTakenError)
async def email_taken_handler(request: Request, exc: EmailTakenError) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"error": "Email is already taken."},
        headers={"X-Module": "candidates"},
    )


@app.get("/", response_class=PlainTextResponse)
def hello() -> str:
    return "Hello, World!"


@app.get("/increment/{count}")
def increment(count: int, by: int = 1) -> IncrementResult:
    return IncrementResult(count=count + by)


app.include_router(health)
app.include_router(candidates)


# Scalar UI (FastAPI ships Swagger UI at /docs by default)
@app.get("/scalar", include_in_schema=False)
def scalar() -> HTMLResponse:
    return HTMLResponse(
        '<script id="api-reference" data-url="/openapi.json"></script>'
        '<script src="https://cdn.jsdelivr.net/npm/@scalar/api-reference"></script>'
    )
