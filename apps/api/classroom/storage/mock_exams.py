"""Durable, owner-scoped timed mock exams, independent of classroom grading."""

from datetime import datetime, timedelta
from hashlib import sha256
from math import ceil
from typing import Annotated, Literal
from uuid import UUID, uuid4

from pydantic import Field, computed_field
from sqlalchemy import JSON, ForeignKey, Index, String, UniqueConstraint, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from classroom.domain.lesson import ConceptIdentifier, DomainModel
from classroom.domain.mock_exam import (
    Difficulty,
    ExamItem,
    ExamQuestion,
    available_items,
    make_items,
)
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.models import TIMESTAMP, Base
from classroom.storage.repository import Repository, as_utc, now

FinalState = Literal["submitted", "expired"]


class TimingPolicy(DomainModel):
    version: Annotated[int, Field(ge=1, strict=True)]
    default_minutes: Annotated[int, Field(ge=5, le=90, strict=True)]

    @computed_field
    @property
    def adjusted_max_minutes(self) -> int:
        return max(90, 10 * self.default_minutes)


# Bump the version whenever the default or adjustment rules change.
TIMING_POLICY = TimingPolicy(version=1, default_minutes=15)


class ExamSelection(DomainModel):
    topics: Annotated[tuple[ConceptIdentifier, ...], Field(min_length=1, max_length=3)]
    difficulty: Difficulty
    questions: Annotated[int, Field(ge=1, le=12, strict=True)]


class MockExamSetup(ExamSelection):
    # Preserve the original serialized shape and command digest.
    minutes: Annotated[int, Field(ge=5, le=90, strict=True)]


class StandardExamSetup(MockExamSetup):
    mode: Literal["standard"]
    policy_version: Annotated[int, Field(ge=1, strict=True)]


class AdjustedExamSetup(ExamSelection):
    # Historical reads and exact replays must not depend on today's policy.
    minutes: Annotated[int, Field(ge=5, le=900, strict=True)]
    mode: Literal["adjusted"]
    policy_version: Annotated[int, Field(ge=1, strict=True)]


ExamSetup = MockExamSetup | StandardExamSetup | AdjustedExamSetup


class MockAnswerCommand(DomainModel):
    revision: Annotated[int, Field(ge=1, strict=True)]
    answers: Annotated[dict[UUID, UUID], Field(max_length=12)]


class MockExamBrief(DomainModel):
    id: UUID
    setup: ExamSetup
    status: Literal["active", "submitted", "expired"]
    started_at: datetime
    deadline: datetime


class MockQuestionResult(DomainModel):
    question: UUID
    selected: UUID | None
    correct: UUID
    explanation: str


class MockTopicResult(DomainModel):
    topic: str
    correct: int
    total: int


class MockExamScore(DomainModel):
    correct: int
    incorrect: int
    unanswered: int
    seconds_spent: int
    topics: tuple[MockTopicResult, ...]
    outcomes: tuple[MockQuestionResult, ...]


class MockExamView(MockExamBrief):
    revision: int
    seconds_remaining: int
    questions: tuple[ExamQuestion, ...]
    answers: dict[UUID, UUID]
    score: MockExamScore | None


class MockAttempt(Base):
    __tablename__ = "mock_exam_attempts"
    __table_args__ = (
        UniqueConstraint("owner_id", "command", name="uq_mock_exam_command"),
        Index("ix_mock_exam_owner_started", "owner_id", "started_at", "id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("learners.id"))
    command: Mapped[str] = mapped_column(String(128))
    digest: Mapped[str] = mapped_column(String(64))
    setup: Mapped[dict] = mapped_column(JSON)
    questions: Mapped[list] = mapped_column(JSON)
    answers: Mapped[dict] = mapped_column(JSON)
    revision: Mapped[int]
    started_at: Mapped[datetime] = mapped_column(TIMESTAMP)
    deadline: Mapped[datetime] = mapped_column(TIMESTAMP)
    finished_at: Mapped[datetime | None] = mapped_column(TIMESTAMP)
    state: Mapped[str | None] = mapped_column(String(12))
    submitted_with: Mapped[str | None] = mapped_column(String(128))
    submission_digest: Mapped[str | None] = mapped_column(String(64))


def finish(row: MockAttempt, stamp: datetime, state: FinalState) -> None:
    row.finished_at = stamp
    row.state = state
    row.revision += 1


def expire(row: MockAttempt, stamp: datetime) -> None:
    if row.state is None and stamp >= as_utc(row.deadline):
        finish(row, as_utc(row.deadline), "expired")


def brief(row: MockAttempt) -> MockExamBrief:
    return MockExamBrief(
        id=row.id,
        setup=row.setup,
        status=row.state or "active",
        started_at=as_utc(row.started_at),
        deadline=as_utc(row.deadline),
    )


def items(row: MockAttempt) -> tuple[ExamItem, ...]:
    return tuple(ExamItem.model_validate(item) for item in row.questions)


def score(
    row: MockAttempt,
    snapshot: tuple[ExamItem, ...],
    answers: dict[UUID, UUID],
) -> MockExamScore | None:
    if row.finished_at is None:
        return None
    correct = 0
    totals: dict[str, tuple[int, int]] = {}
    outcomes = []
    for item in snapshot:
        selected = answers.get(item.id)
        valid = selected == item.correct
        correct += int(valid)
        actual, total = totals.get(item.topic, (0, 0))
        totals[item.topic] = (actual + int(valid), total + 1)
        outcomes.append(
            MockQuestionResult(
                question=item.id,
                selected=selected,
                correct=item.correct,
                explanation=item.explanation,
            )
        )
    return MockExamScore(
        correct=correct,
        incorrect=len(answers) - correct,
        unanswered=len(snapshot) - len(answers),
        seconds_spent=max(
            0, int((as_utc(row.finished_at) - as_utc(row.started_at)).total_seconds())
        ),
        topics=tuple(
            MockTopicResult(topic=topic, correct=actual, total=total)
            for topic, (actual, total) in sorted(totals.items())
        ),
        outcomes=tuple(outcomes),
    )


def view(row: MockAttempt, stamp: datetime) -> MockExamView:
    snapshot = items(row)
    public = tuple(
        ExamQuestion(id=item.id, topic=item.topic, prompt=item.prompt, options=item.options)
        for item in snapshot
    )
    answers = {UUID(question): UUID(option) for question, option in row.answers.items()}
    return MockExamView(
        **brief(row).model_dump(),
        revision=row.revision,
        questions=public,
        answers=answers,
        seconds_remaining=max(0, ceil((as_utc(row.deadline) - stamp).total_seconds()))
        if not row.state
        else 0,
        score=score(row, snapshot, answers),
    )


async def owned_attempt(session: AsyncSession, owner: UUID, identifier: UUID) -> MockAttempt:
    row = await session.scalar(
        select(MockAttempt).where(
            MockAttempt.id == identifier,
            MockAttempt.owner_id == owner,
        )
    )
    if row is None:
        raise StorageError(StorageCode.NOT_FOUND)
    return row


class MockExamRepository(Repository):
    async def list(self, owner: UUID) -> tuple[MockExamBrief, ...]:
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            rows = await session.scalars(
                select(MockAttempt)
                .where(MockAttempt.owner_id == owner)
                .order_by(MockAttempt.started_at.desc(), MockAttempt.id.desc())
                .limit(20)
            )
            stamp = now()
            result = []
            for row in rows:
                expire(row, stamp)
                result.append(brief(row))
            return tuple(result)

    async def start(self, owner: UUID, command: str, setup: ExamSetup) -> MockExamView:
        digest = sha256(setup.model_dump_json().encode()).hexdigest()
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            query = select(MockAttempt).where(MockAttempt.owner_id == owner)
            prior = await session.scalar(query.where(MockAttempt.command == command))
            if prior is not None:
                if prior.digest != digest:
                    raise StorageError(StorageCode.CONFLICT)
                stamp = now()
                expire(prior, stamp)
                return view(prior, stamp)
            if isinstance(setup, (StandardExamSetup, AdjustedExamSetup)):
                policy = TIMING_POLICY
                if setup.policy_version != policy.version:
                    raise StorageError(StorageCode.CONFLICT)
                if setup.minutes > policy.adjusted_max_minutes:
                    raise StorageError(StorageCode.INVALID_INPUT)
            existing = tuple(await session.scalars(query.limit(100)))
            if len(existing) >= 100:
                raise StorageError(StorageCode.CONFLICT)
            stamp = now()
            for row in existing:
                expire(row, stamp)
                if row.state is None:
                    raise StorageError(StorageCode.CONFLICT)
            if (
                len(set(setup.topics)) != len(setup.topics)
                or any(not available_items((topic,), setup.difficulty) for topic in setup.topics)
                or not len(setup.topics)
                <= setup.questions
                <= available_items(setup.topics, setup.difficulty)
            ):
                raise StorageError(StorageCode.INVALID_INPUT)
            snapshot = make_items(setup.topics, setup.difficulty, setup.questions)
            row = MockAttempt(
                id=uuid4(),
                owner_id=owner,
                command=command,
                digest=digest,
                setup=setup.model_dump(mode="json"),
                questions=[item.model_dump(mode="json") for item in snapshot],
                answers={},
                revision=1,
                started_at=stamp,
                deadline=stamp + timedelta(minutes=setup.minutes),
            )
            session.add(row)
            return view(row, stamp)

    async def get(self, owner: UUID, identifier: UUID) -> MockExamView:
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            row = await owned_attempt(session, owner, identifier)
            stamp = now()
            expire(row, stamp)
            return view(row, stamp)

    async def record(
        self,
        owner: UUID,
        identifier: UUID,
        body: MockAnswerCommand,
        submission: str | None = None,
    ) -> MockExamView:
        payload = body.model_dump(mode="json")
        digest = sha256(
            str(body.revision).encode()
            + b":"
            + b",".join(
                question.bytes + answer.bytes for question, answer in sorted(body.answers.items())
            )
        ).hexdigest()
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            row = await owned_attempt(session, owner, identifier)
            stamp = now()
            expire(row, stamp)
            if row.state is not None:
                if (
                    submission
                    and submission == row.submitted_with
                    and digest != row.submission_digest
                ):
                    raise StorageError(StorageCode.CONFLICT)
                return view(row, stamp)
            if row.revision != body.revision:
                raise StorageError(StorageCode.CONFLICT)
            options = {item.id: {option.id for option in item.options} for item in items(row)}
            if any(
                answer not in options.get(question, ()) for question, answer in body.answers.items()
            ):
                raise StorageError(StorageCode.INVALID_INPUT)
            if submission:
                row.answers = payload["answers"]
                row.submitted_with = submission
                row.submission_digest = digest
                finish(row, stamp, "submitted")
            elif row.answers != payload["answers"]:
                row.answers = payload["answers"]
                row.revision += 1
            return view(row, stamp)
