"""Private, versioned goals for examination preparation."""

from datetime import date, timedelta
from hashlib import sha256
from typing import Annotated
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import Field, model_validator
from sqlalchemy import JSON, ForeignKey, Index, String, UniqueConstraint, select
from sqlalchemy.orm import Mapped, mapped_column

from classroom.adaptive.catalog import MVP_CURRICULUM
from classroom.domain.lesson import ConceptIdentifier, DomainModel
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.decks import DeckTitle
from classroom.storage.models import Base
from classroom.storage.repository import Repository, now

StudyDay = Annotated[int, Field(ge=0, le=6, strict=True)]
Minutes = Annotated[int, Field(ge=15, le=360, strict=True)]
Revision = Annotated[int, Field(ge=1, strict=True)]


class ExamGoalBody(DomainModel):
    title: DeckTitle
    exam_date: date
    timezone: Annotated[str, Field(min_length=1, max_length=80)]
    topics: Annotated[tuple[ConceptIdentifier, ...], Field(min_length=1, max_length=12)]
    daily_minutes: Minutes
    study_days: Annotated[tuple[StudyDay, ...], Field(min_length=1, max_length=7)]
    priority_topics: Annotated[tuple[ConceptIdentifier, ...], Field(max_length=12)] = ()

    @model_validator(mode="after")
    def validate_scope(self) -> "ExamGoalBody":
        known = {topic.id for topic in MVP_CURRICULUM.topics}
        if set(self.topics) - known or set(self.priority_topics) - set(self.topics):
            raise ValueError("Choose only reviewed topics, with priorities from that selection.")
        if any(
            len(set(items)) != len(items)
            for items in (self.topics, self.priority_topics, self.study_days)
        ):
            raise ValueError("Study days and topic selections must be unique.")
        try:
            ZoneInfo(self.timezone)
        except (ValueError, ZoneInfoNotFoundError):
            raise ValueError("Choose a supported IANA time zone.") from None
        return self


class GoalRevision(DomainModel):
    revision: Revision


class ExamGoalChange(GoalRevision):
    goal: ExamGoalBody


class ExamGoalView(ExamGoalChange):
    id: UUID


class ExamGoal(Base):
    __tablename__ = "examination_goals"
    __table_args__ = (
        UniqueConstraint("owner_id", "command", name="uq_examination_goal_command"),
        Index("ix_examination_goal_owner", "owner_id", "id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("learners.id"))
    command: Mapped[str] = mapped_column(String(128))
    digest: Mapped[str] = mapped_column(String(64))
    revision: Mapped[int]
    goal: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))


def view(row: ExamGoal) -> ExamGoalView:
    if row.goal is None:
        raise StorageError(StorageCode.NOT_FOUND)
    return ExamGoalView(
        id=row.id, revision=row.revision, goal=ExamGoalBody.model_validate(row.goal)
    )


def verify_date(body: ExamGoalBody) -> None:
    today = now().astimezone(ZoneInfo(body.timezone)).date()
    if not today <= body.exam_date <= today + timedelta(days=730):
        raise StorageError(StorageCode.INVALID_INPUT)


class ExamGoalRepository(Repository):
    async def list(self, owner: UUID) -> tuple[ExamGoalView, ...]:
        async with self._read() as session:
            rows = await session.scalars(
                select(ExamGoal)
                .where(ExamGoal.owner_id == owner, ExamGoal.goal.is_not(None))
                .order_by(ExamGoal.id)
                .limit(20)
            )
            return tuple(map(view, rows))

    async def create(self, owner: UUID, command: str, goal: ExamGoalBody) -> ExamGoalView:
        digest = sha256(goal.model_dump_json().encode()).hexdigest()
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            owned = select(ExamGoal).where(ExamGoal.owner_id == owner)
            saved = await session.scalar(owned.where(ExamGoal.command == command))
            if saved is not None:
                if saved.digest != digest:
                    raise StorageError(StorageCode.CONFLICT)
                return view(saved)
            verify_date(goal)
            rows = tuple(await session.scalars(owned.with_only_columns(ExamGoal.goal).limit(200)))
            if len(rows) >= 200 or sum(item is not None for item in rows) >= 20:
                raise StorageError(StorageCode.CONFLICT)
            row = ExamGoal(
                id=uuid4(),
                owner_id=owner,
                command=command,
                digest=digest,
                revision=1,
                goal=goal.model_dump(mode="json"),
            )
            session.add(row)
            return view(row)

    async def change(
        self, owner: UUID, identifier: UUID, revision: int, goal: ExamGoalBody | None
    ) -> ExamGoalView | None:
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            row = await session.scalar(
                select(ExamGoal).where(
                    ExamGoal.owner_id == owner,
                    ExamGoal.id == identifier,
                    ExamGoal.goal.is_not(None),
                )
            )
            if row is None:
                raise StorageError(StorageCode.NOT_FOUND)
            if revision != row.revision:
                raise StorageError(StorageCode.CONFLICT)
            from classroom.storage.checklists import StudyChecklist

            checklist = await session.get(StudyChecklist, identifier)
            if goal is None:
                if checklist is not None:
                    await session.delete(checklist)
                row.goal = None
                row.revision += 1
                return None
            verify_date(goal)
            value = goal.model_dump(mode="json")
            if value != row.goal:
                if checklist is not None:
                    await session.delete(checklist)
                row.goal = value
                row.revision += 1
            return view(row)
