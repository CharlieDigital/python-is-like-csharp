import os
from collections.abc import Iterator

from models import Base
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

# Swap for "postgresql+psycopg://postgres:postgres@127.0.0.1:5432/ef" in real life
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///race.db")


def make_engine(url: str = DATABASE_URL) -> Engine:
    if url.endswith(":memory:") or url == "sqlite://":
        # One shared connection so every Session sees the same in-memory database
        return create_engine(
            url,
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
    return create_engine(url)


engine = make_engine()


def create_schema(target: Engine = engine) -> None:
    Base.metadata.create_all(target)


def get_session() -> Iterator[Session]:
    """FastAPI dependency: one Session per request (a scoped DbContext)."""
    with Session(engine) as session:
        yield session
