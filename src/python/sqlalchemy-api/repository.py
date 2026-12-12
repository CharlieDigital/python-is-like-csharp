from dataclasses import dataclass
from datetime import datetime, timedelta

from models import Race, RaceResult, Runner
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload


@dataclass(frozen=True)
class RunnerRaceResult:
    runner_name: str
    race_name: str
    position: int
    time: timedelta
    race_date: datetime


class ResultsRepository:
    def __init__(self, session: Session) -> None:  # injected via Depends
        self.session = session

    def top10_finishes_by_runner(self, email: str) -> list[RunnerRaceResult]:
        stmt = (
            select(
                Runner.name.label("runner_name"),
                Race.name.label("race_name"),
                RaceResult.position,
                RaceResult.time,
                Race.date.label("race_date"),
            )
            .select_from(RaceResult)
            .join(Runner)
            .join(Race)
            .where(Runner.email == email, RaceResult.position <= 10)
            .order_by(RaceResult.position)
        )
        return [RunnerRaceResult(**row._asdict()) for row in self.session.execute(stmt)]

    def runner_results(self, email: str) -> Runner:
        stmt = (
            select(Runner)
            .where(Runner.email == email)
            .options(selectinload(Runner.race_results), selectinload(Runner.races))
        )
        return self.session.scalars(stmt).one()
