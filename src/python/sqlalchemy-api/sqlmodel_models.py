from sqlmodel import Field, Relationship, SQLModel


class RunnerBase(SQLModel):
    """Shared fields: a Pydantic model that is *not* a table."""

    name: str
    email: str = Field(index=True)
    country: str


class Runner(RunnerBase, table=True):
    """The table: a SQLAlchemy model *and* a Pydantic model in one class."""

    id: int | None = Field(default=None, primary_key=True)
    race_results: list[RaceResult] = Relationship(back_populates="runner")


class RunnerCreate(RunnerBase):
    """Request body: no `id`, the database assigns it."""


class RunnerPublic(RunnerBase):
    """Response body: `id` is always present."""

    id: int


class Race(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    distance_km: float


class RaceResult(SQLModel, table=True):
    runner_id: int = Field(foreign_key="runner.id", primary_key=True)
    race_id: int = Field(foreign_key="race.id", primary_key=True)
    position: int

    runner: Runner = Relationship(back_populates="race_results")
