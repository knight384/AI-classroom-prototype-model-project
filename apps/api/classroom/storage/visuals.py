"""Private saved copies of validated reviewed visuals."""

import hashlib
import json
from datetime import datetime
from uuid import UUID, uuid4

from pydantic import TypeAdapter
from sqlalchemy import (
    JSON,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    delete,
    func,
    select,
)
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from classroom.domain.lesson import DomainModel
from classroom.job_contracts import JobError, JobKind, JobState, Lease
from classroom.note_contracts import DocumentNoteSource
from classroom.storage.capacity import study_capacity
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.fencing import active_lease, complete_study_job
from classroom.storage.models import Base, Job, Lesson
from classroom.storage.repository import Repository, as_utc, now
from classroom.tutor_contracts import TutorCitation, TutorJobView
from classroom.visual_contracts import ReviewedVisual
from classroom.visual_generation import GeneratedVisual, VisualSource
from classroom.visuals import reviewed_visual

SOURCE = TypeAdapter(VisualSource)


class SavedVisualSummary(DomainModel):
    id: UUID
    topic_id: str
    title: str
    created_at: datetime


class SavedVisualView(SavedVisualSummary):
    scene: ReviewedVisual | GeneratedVisual
    source: VisualSource | None = None
    citations: tuple[TutorCitation, ...] = ()


class SavedVisual(Base):
    __tablename__ = "saved_visuals"
    __table_args__ = (
        UniqueConstraint("owner_id", "command", name="uq_saved_visual_command"),
        Index("ix_saved_visual_owner_created", "owner_id", "created_at", "id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("learners.id"))
    command: Mapped[str] = mapped_column(String(128))
    topic_id: Mapped[str] = mapped_column(String(100))
    scene: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))
    source: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))
    digest: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    deleted: Mapped[bool]


def view(row: SavedVisual) -> SavedVisualView:
    if row.deleted or row.scene is None:
        raise StorageError(StorageCode.NOT_FOUND)
    if row.digest is None:
        scene = ReviewedVisual.model_validate(row.scene)
        citations = ()
    else:
        scene = GeneratedVisual.model_validate(row.scene["visual"])
        citations = tuple(TutorCitation.model_validate(item) for item in row.scene["citations"])
    return SavedVisualView(
        id=row.id,
        topic_id=row.topic_id,
        title=scene.title,
        scene=scene,
        source=SOURCE.validate_python(row.source) if row.source else None,
        citations=citations,
        created_at=as_utc(row.created_at),
    )


class VisualRepository(Repository):
    async def save(self, owner: UUID, command: str, topic_id: str) -> SavedVisualView:
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            owned = select(SavedVisual).where(SavedVisual.owner_id == owner)
            prior = await session.scalar(owned.where(SavedVisual.command == command))
            if prior is not None:
                if prior.digest is not None or prior.topic_id != topic_id:
                    raise StorageError(StorageCode.CONFLICT)
                return view(prior)
            await self.quota(session, owner)
            scene = reviewed_visual(topic_id)
            row = SavedVisual(
                id=uuid4(),
                owner_id=owner,
                command=command,
                topic_id=topic_id,
                scene=scene.model_dump(mode="json"),
                created_at=now(),
                deleted=False,
            )
            session.add(row)
            return view(row)

    async def quota(self, session: AsyncSession, owner: UUID) -> None:
        active, total = (
            await session.execute(
                select(func.count().filter(SavedVisual.deleted.is_(False)), func.count())
                .select_from(SavedVisual)
                .where(SavedVisual.owner_id == owner)
            )
        ).one()
        if active >= 20 or total >= 200:
            raise StorageError(StorageCode.CONFLICT)

    async def list(self, owner: UUID) -> tuple[SavedVisualSummary, ...]:
        async with self._read() as session:
            rows = await session.scalars(
                select(SavedVisual)
                .where(
                    SavedVisual.owner_id == owner,
                    SavedVisual.deleted.is_(False),
                    SavedVisual.scene.is_not(None),
                )
                .order_by(SavedVisual.created_at.desc(), SavedVisual.id)
                .limit(20)
            )
            return tuple(
                SavedVisualSummary(
                    id=row.id,
                    topic_id=row.topic_id,
                    title=view(row).title,
                    created_at=as_utc(row.created_at),
                )
                for row in rows
            )

    async def read(self, owner: UUID, identifier: UUID) -> SavedVisualView:
        async with self._read() as session:
            row = await session.scalar(
                select(SavedVisual).where(
                    SavedVisual.owner_id == owner,
                    SavedVisual.id == identifier,
                )
            )
            if row is None:
                raise StorageError(StorageCode.NOT_FOUND)
            return view(row)

    async def delete(self, owner: UUID, identifier: UUID) -> None:
        async with self._owned_write(owner) as (session, learner):
            row = await session.scalar(
                select(SavedVisual).where(
                    SavedVisual.owner_id == owner,
                    SavedVisual.id == identifier,
                )
            )
            if row is None or row.deleted or learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            await withdraw(session, row)

    async def accept(
        self, owner: UUID, command: str, source: VisualSource, attempts: int
    ) -> TutorJobView:
        payload = source.model_dump(mode="json")
        if isinstance(source, DocumentNoteSource):
            payload["documents"] = sorted(set(payload["documents"]))
        digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            prior = await session.scalar(
                select(SavedVisual).where(
                    SavedVisual.owner_id == owner,
                    SavedVisual.command == command,
                )
            )
            if prior is not None:
                if prior.digest != digest:
                    raise StorageError(StorageCode.CONFLICT)
                return await job_view(session, owner, prior.id)
            await self.quota(session, owner)
            if (
                await session.scalar(
                    select(Job.id)
                    .where(
                        Job.owner_id == owner,
                        Job.kind == JobKind.VISUAL,
                        Job.state.in_((JobState.QUEUED, JobState.RUNNING)),
                    )
                    .limit(1)
                )
                is not None
            ):
                raise StorageError(StorageCode.CONFLICT)
            await check_source(session, owner, source)
            identifier, stamp = uuid4(), now()
            await study_capacity(session, owner)
            session.add_all(
                (
                    SavedVisual(
                        id=identifier,
                        owner_id=owner,
                        command=command,
                        topic_id=source.kind,
                        source=payload,
                        digest=digest,
                        created_at=stamp,
                        deleted=False,
                    ),
                    Job(
                        id=identifier,
                        owner_id=owner,
                        operation_id=identifier,
                        memory_epoch=learner.memory_epoch,
                        kind=JobKind.VISUAL,
                        state=JobState.QUEUED,
                        attempts=0,
                        max_attempts=attempts,
                        generation=0,
                        scheduled_at=stamp,
                        created_at=stamp,
                        updated_at=stamp,
                    ),
                )
            )
            return TutorJobView(id=identifier, state=JobState.QUEUED)

    async def status(self, owner: UUID, identifier: UUID) -> TutorJobView:
        async with self._read() as session:
            return await job_view(session, owner, identifier)

    async def pending(self, owner: UUID) -> tuple[TutorJobView, ...]:
        async with self._read() as session:
            rows = await session.scalars(
                select(Job).where(
                    Job.owner_id == owner,
                    Job.kind == JobKind.VISUAL,
                    Job.state.in_((JobState.QUEUED, JobState.RUNNING)),
                )
            )
            return tuple(TutorJobView(id=row.id, state=row.state) for row in rows)

    async def work(self, lease: Lease) -> VisualSource:
        async with self._owned_write(lease.owner_id) as (session, _):
            return await work_source(session, lease)

    async def publish(
        self,
        lease: Lease,
        visual: GeneratedVisual,
        citations: tuple[TutorCitation, ...],
    ) -> None:
        async with self._owned_write(lease.owner_id) as (session, _):
            await work_source(session, lease)
            row = await session.get(SavedVisual, lease.job_id)
            assert row is not None
            row.scene = {
                "visual": visual.model_dump(mode="json"),
                "citations": [item.model_dump(mode="json") for item in citations],
            }
            await complete_study_job(session, lease, now())


async def job_view(session: AsyncSession, owner: UUID, identifier: UUID) -> TutorJobView:
    job = await session.scalar(
        select(Job).where(
            Job.owner_id == owner,
            Job.id == identifier,
            Job.kind == JobKind.VISUAL,
        )
    )
    if job is None:
        raise StorageError(StorageCode.NOT_FOUND)
    return TutorJobView(id=identifier, state=job.state)


async def check_source(session: AsyncSession, owner: UUID, source: VisualSource) -> None:
    if isinstance(source, DocumentNoteSource):
        from classroom.storage.study import StudyDocument

        requested = set(source.documents)
        found = await session.scalars(
            select(StudyDocument.id).where(
                StudyDocument.owner_id == owner,
                StudyDocument.id.in_(requested),
                StudyDocument.status == "ready",
            )
        )
        if set(found) != requested:
            raise StorageError(StorageCode.NOT_FOUND)
    elif (
        await session.scalar(
            select(Lesson.id).where(
                Lesson.owner_id == owner,
                Lesson.id == source.lesson,
                Lesson.status == "completed",
            )
        )
        is None
    ):
        raise StorageError(StorageCode.NOT_FOUND)


async def work_source(session: AsyncSession, lease: Lease) -> VisualSource:
    if active_lease.get() != lease or lease.kind != JobKind.VISUAL:
        raise JobError("lease_lost")
    row = await session.scalar(
        select(SavedVisual).where(
            SavedVisual.id == lease.job_id,
            SavedVisual.owner_id == lease.owner_id,
        )
    )
    if row is None or row.deleted or row.source is None:
        raise JobError("lease_lost")
    source = SOURCE.validate_python(row.source)
    await check_source(session, lease.owner_id, source)
    return source


async def withdraw(session: AsyncSession, row: SavedVisual) -> None:
    if row.digest is not None:
        await session.execute(
            delete(Job).where(
                Job.kind == JobKind.VISUAL,
                Job.owner_id == row.owner_id,
                Job.id == row.id,
            )
        )
    row.deleted = True
    row.scene = None
    row.source = None


async def withdraw_document_visuals(session: AsyncSession, owner: UUID, document: UUID) -> None:
    rows = await session.scalars(
        select(SavedVisual).where(
            SavedVisual.owner_id == owner,
            SavedVisual.deleted.is_(False),
            SavedVisual.digest.is_not(None),
        )
    )
    for row in rows:
        if row.source and str(document) in row.source.get("documents", []):
            await withdraw(session, row)
