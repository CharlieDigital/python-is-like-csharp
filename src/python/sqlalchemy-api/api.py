from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from typing import Annotated

from database import create_schema, get_session
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict
from repository import ResultsRepository
from sqlalchemy.exc import NoResultFound
from sqlalchemy.orm import Session

SessionDep = Annotated[Session, Depends(get_session)]


def get_repository(session: SessionDep) -> ResultsRepository:
    return ResultsRepository(session)


RepositoryDep = Annotated[ResultsRepository, Depends(get_repository)]


class RunnerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    country: str


class RaceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    date: datetime
    distance_km: float


class RaceResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    runner_id: int
    race_id: int
    bib_number: int
    position: int
    time: timedelta


class RunnerResults(BaseModel):
    runner: RunnerOut
    results: list[RaceResultOut]
    races: list[RaceOut]


class RunnerRaceResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    runner_name: str
    race_name: str
    position: int
    time: timedelta
    race_date: datetime


@asynccontextmanager
async def lifespan(_: FastAPI):
    create_schema()  # Demo only; use Alembic migrations in real apps
    yield


app = FastAPI(title="sqlalchemy-api", lifespan=lifespan)


@app.get("/")
def hello() -> str:
    return "Hello, World!"


@app.get("/top10/{email}")
def get_top10_finishes_by_runner(
    email: str, repository: RepositoryDep
) -> list[RunnerRaceResultOut]:
    return [
        RunnerRaceResultOut.model_validate(r)
        for r in repository.top10_finishes_by_runner(email)
    ]


@app.get("/results/{email}")
def get_runner_results(email: str, repository: RepositoryDep) -> RunnerResults:
    try:
        runner = repository.runner_results(email)
    except NoResultFound:
        raise HTTPException(status_code=404, detail="No such runner") from None

    return RunnerResults(
        runner=RunnerOut.model_validate(runner),
        results=[RaceResultOut.model_validate(r) for r in runner.race_results],
        races=[RaceOut.model_validate(r) for r in runner.races],
    )
