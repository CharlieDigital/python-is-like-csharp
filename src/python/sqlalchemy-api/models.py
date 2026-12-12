from datetime import datetime, timedelta

from sqlalchemy import ForeignKey, Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Runner(Base):
    __tablename__ = "runner"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    email: Mapped[str] = mapped_column(index=True)
    country: Mapped[str]

    race_results: Mapped[list[RaceResult]] = relationship(back_populates="runner")
    # Skip navigation through the results table (read-only, like `Runner.Races`)
    races: Mapped[list[Race]] = relationship(
        secondary="race_result", viewonly=True, back_populates="runners"
    )


class Race(Base):
    __tablename__ = "race"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    date: Mapped[datetime] = mapped_column(index=True)
    distance_km: Mapped[float]

    race_results: Mapped[list[RaceResult]] = relationship(back_populates="race")
    runners: Mapped[list[Runner]] = relationship(
        secondary="race_result", viewonly=True, back_populates="races"
    )


class RaceResult(Base):
    __tablename__ = "race_result"
    __table_args__ = (Index("ix_race_result_bib_number", "bib_number"),)

    # Composite primary key: (runner_id, race_id)
    runner_id: Mapped[int] = mapped_column(ForeignKey("runner.id"), primary_key=True)
    race_id: Mapped[int] = mapped_column(ForeignKey("race.id"), primary_key=True)
    bib_number: Mapped[int]
    position: Mapped[int]
    time: Mapped[timedelta]

    runner: Mapped[Runner] = relationship(back_populates="race_results")
    race: Mapped[Race] = relationship(back_populates="race_results")
