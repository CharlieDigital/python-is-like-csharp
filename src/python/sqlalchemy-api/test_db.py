from collections.abc import Iterator
from datetime import datetime, timedelta

import api
import pytest
import sqlmodel_models as sm
from database import get_session, make_engine
from fastapi.testclient import TestClient
from models import Base, Race, RaceResult, Runner
from repository import ResultsRepository
from sqlalchemy import Engine, event, select
from sqlalchemy.orm import Session, selectinload
from sqlmodel import Session as SQLModelSession
from sqlmodel import SQLModel, col
from sqlmodel import select as sqlmodel_select


class StatementCounter:
    """Counts the SQL statements an engine runs (to spot N+1 problems)."""

    def __init__(self, engine: Engine) -> None:
        self.statements: list[str] = []
        event.listen(engine, "before_cursor_execute", self._on_execute)

    def _on_execute(self, conn, cursor, statement, parameters, context, many):  # noqa: ANN001
        self.statements.append(statement)

    def reset(self) -> None:
        self.statements.clear()

    @property
    def count(self) -> int:
        return len(self.statements)


@pytest.fixture
def engine() -> Engine:
    engine = make_engine("sqlite://")
    Base.metadata.create_all(engine)
    return engine


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    with Session(engine) as session:
        yield session


def seed(session: Session) -> Runner:
    """Ada finishes 1st in New York and 5th in Boston; Alan only runs Boston."""
    ada = Runner(name="Ada Lovelace", email="ada@example.org", country="UK")
    alan = Runner(name="Alan Turing", email="alan@example.org", country="UK")
    nyc = Race(
        name="New York City Marathon", date=datetime(2026, 11, 1), distance_km=42.195
    )
    boston = Race(
        name="Boston Marathon", date=datetime(2026, 4, 20), distance_km=42.195
    )

    session.add_all(
        [
            RaceResult(
                runner=ada,
                race=nyc,
                bib_number=1,
                position=1,
                time=timedelta(minutes=120),
            ),
            RaceResult(
                runner=ada,
                race=boston,
                bib_number=1,
                position=5,
                time=timedelta(minutes=145),
            ),
            RaceResult(
                runner=alan,
                race=boston,
                bib_number=2,
                position=11,
                time=timedelta(minutes=190),
            ),
        ]
    )
    session.commit()
    return ada


# ---------- Writing data ----------


def test_add_race(session: Session):
    session.add(Race(name="NYC", date=datetime(2026, 11, 1), distance_km=42.195))
    session.commit()
    session.expunge_all()  # like ChangeTracker.Clear()

    race = session.scalars(select(Race)).first()

    assert race is not None
    assert race.name == "NYC"


def test_add_runner(session: Session):
    session.add(Runner(name="Ada Lovelace", email="ada@example.org", country="UK"))
    session.commit()

    assert session.scalars(select(Runner)).one().email == "ada@example.org"


def test_unit_of_work_writes_the_graph_on_commit(engine: Engine, session: Session):
    counter = StatementCounter(engine)
    runner = Runner(name="Ada Lovelace", email="ada@example.org", country="UK")
    race = Race(name="NYC", date=datetime(2026, 11, 1), distance_km=42.195)
    runner.race_results = [
        RaceResult(race=race, bib_number=1, position=1, time=timedelta(minutes=120))
    ]

    session.add(runner)  # tracked, not written
    assert counter.count == 0

    session.commit()  # one transaction: runner, race, result

    inserts = [s for s in counter.statements if s.startswith("INSERT")]
    assert len(inserts) == 3
    assert runner.id is not None  # the database-generated key is back on the object


def test_rollback_discards_pending_work(session: Session):
    session.add(Runner(name="Ada Lovelace", email="ada@example.org", country="UK"))
    session.flush()  # sent to the database, not committed

    session.rollback()

    assert session.scalars(select(Runner)).all() == []


# ---------- Reading data ----------


def test_where_composes(session: Session):
    seed(session)

    both = session.scalars(
        select(Runner)
        .where(Runner.name.startswith("Ada"))
        .where(Runner.name == "Alan Turing")
    ).all()
    either = session.scalars(
        select(Runner).where(
            Runner.name.startswith("Ada") | Runner.name.startswith("Alan")
        )
    ).all()

    assert both == []
    assert len(either) == 2


def test_complex_filter_on_the_navigation(session: Session):
    seed(session)

    stmt = select(Runner).where(
        Runner.race_results.any(
            (RaceResult.position <= 10)
            & (RaceResult.time <= timedelta(hours=2))
            & RaceResult.race.has(Race.name.contains("New"))
        )
    )

    assert [r.email for r in session.scalars(stmt)] == ["ada@example.org"]


def test_top10_projection(session: Session):
    seed(session)

    top10 = ResultsRepository(session).top10_finishes_by_runner("ada@example.org")

    assert [(r.race_name, r.position) for r in top10] == [
        ("New York City Marathon", 1),
        ("Boston Marathon", 5),
    ]
    assert top10[0].runner_name == "Ada Lovelace"
    assert top10[0].time == timedelta(minutes=120)


def test_runner_results_eager_loads_in_two_extra_queries(
    engine: Engine, session: Session
):
    seed(session)
    session.expunge_all()
    counter = StatementCounter(engine)

    runner = ResultsRepository(session).runner_results("ada@example.org")
    _ = [r.race.name for r in runner.race_results], [r.name for r in runner.races]

    # 1 for the runner, 1 for race_results, 1 for races.  The `.race` lookups are
    # served from the identity map (the `races` query already loaded them)
    assert counter.count == 3
    assert len(runner.race_results) == 2


def test_lazy_loading_causes_n_plus_one(engine: Engine, session: Session):
    seed(session)
    session.expunge_all()
    counter = StatementCounter(engine)

    results = session.scalars(select(RaceResult)).all()
    _ = [r.race.name for r in results]  # touching `.race` fires a query per row

    # Boston is shared and cached in the identity map, so 2 races => 2 loads
    assert counter.count == 1 + 2


def test_selectinload_fixes_n_plus_one(engine: Engine, session: Session):
    seed(session)
    session.expunge_all()
    counter = StatementCounter(engine)

    results = session.scalars(
        select(RaceResult).options(selectinload(RaceResult.race))
    ).all()
    _ = [r.race.name for r in results]

    assert counter.count == 2  # one for the results, one for all their races


# ---------- The API on top ----------


@pytest.fixture
def client(engine: Engine) -> Iterator[TestClient]:
    def override() -> Iterator[Session]:
        with Session(engine) as s:
            yield s

    api.app.dependency_overrides[get_session] = override
    with Session(engine) as s:
        seed(s)
    yield TestClient(api.app)
    api.app.dependency_overrides.clear()


def test_api_top10(client: TestClient):
    response = client.get("/top10/ada@example.org")

    assert response.status_code == 200
    body = response.json()
    assert [r["position"] for r in body] == [1, 5]
    assert body[0]["runner_name"] == "Ada Lovelace"


def test_api_results(client: TestClient):
    response = client.get("/results/ada@example.org")

    assert response.status_code == 200
    body = response.json()
    assert body["runner"]["name"] == "Ada Lovelace"
    assert len(body["results"]) == 2
    assert len(body["races"]) == 2


def test_api_results_for_unknown_runner_is_404(client: TestClient):
    assert client.get("/results/nobody@example.org").status_code == 404


# ---------- SQLModel ----------


def test_sqlmodel_round_trip():
    engine = make_engine("sqlite://")
    SQLModel.metadata.create_all(engine)

    with SQLModelSession(engine) as session:
        # Validate input with the non-table model, then persist the table model
        payload = sm.RunnerCreate(
            name="Ada Lovelace", email="ada@example.org", country="UK"
        )
        runner = sm.Runner.model_validate(payload)
        session.add(runner)
        session.commit()
        session.refresh(runner)

        found = session.exec(
            sqlmodel_select(sm.Runner).where(col(sm.Runner.name).startswith("Ada"))
        ).one()

        assert found.id is not None
        public = sm.RunnerPublic.model_validate(found)
        assert public.model_dump() == {
            "id": found.id,
            "name": "Ada Lovelace",
            "email": "ada@example.org",
            "country": "UK",
        }


def test_sqlmodel_rejects_bad_input():
    with pytest.raises(ValueError):
        sm.RunnerCreate.model_validate({"name": "Ada"})
