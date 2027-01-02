"""Durable commands for new private notes."""

import hashlib
import json
from typing import Any
from uuid import UUID, uuid4

from pydantic import TypeAdapter
from sqlalchemy import JSON, ForeignKey, String, UniqueConstraint, delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from classroom.adaptive.catalog import MVP_CURRICULUM
from classroom.job_contracts import JobError, JobKind, JobState, Lease
from classroom.note_contracts import DocumentNoteSource, LessonNoteSource, NoteSource
from classroom.storage.capacity import study_capacity
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.fencing import active_lease
from classroom.storage.models import Base, Job, Lesson
from classroom.storage.notes import NoteRepository
from classroom.storage.repository import now
from classroom.tutor_contracts import TutorJobView

SOURCE = TypeAdapter(NoteSource)


class NoteCommand(Base):
    __tablename__ = "note_commands"
    __table_args__ = (UniqueConstraint("owner_id", "key", name="uq_note_command_key"),)

    id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("learners.id"))
    key: Mapped[str] = mapped_column(String(128))
    digest: Mapped[str] = mapped_column(String(64))
    payload: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


async def invalidate_note_commands(
    session: AsyncSession,
    owner: UUID,
    *,
    identifier: UUID | None = None,
    document: UUID | None = None,
) -> None:
    if identifier is None and document is None:
        raise ValueError("A note or document is required")
    query = select(NoteCommand).where(NoteCommand.owner_id == owner)
    if identifier is not None:
        query = query.where(NoteCommand.id == identifier)
    commands = await session.scalars(query)
    expired = []
    for command in commands:
        if command.payload is None:
            continue
        if document is None or str(document) in command.payload.get("documents", []):
            command.payload = None
            expired.append(command.id)
    if expired:
        await session.execute(
            delete(Job).where(
                Job.owner_id == owner,
                Job.kind == JobKind.NOTE,
                Job.id.in_(expired),
            )
        )


class NoteJobRepository(NoteRepository):
    async def accept(
        self, owner: UUID, key: str, source: NoteSource, attempts: int, *, max_receipts: int = 200
    ) -> TutorJobView:
        from classroom.storage.study import StudyDocument

        payload = source.model_dump(mode="json")
        digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            previous = await session.scalar(
                select(NoteCommand).where(
                    NoteCommand.owner_id == owner,
                    NoteCommand.key == key,
                )
            )
            if previous is not None:
                if previous.digest != digest:
                    raise StorageError(StorageCode.CONFLICT)
                return TutorJobView(
                    id=previous.id, state=(await self._job(session, owner, previous.id)).state
                )
            await self.quota(session, owner)
            limit = await session.scalar(
                select(func.count())
                .select_from(NoteCommand)
                .where(
                    NoteCommand.owner_id == owner,
                )
            )
            if limit is not None and limit >= max_receipts:
                raise StorageError(StorageCode.CONFLICT)
            if (
                await session.scalar(
                    select(Job.id)
                    .where(
                        Job.owner_id == owner,
                        Job.kind == JobKind.NOTE,
                        Job.state.in_((JobState.QUEUED, JobState.RUNNING)),
                    )
                    .limit(1)
                )
                is not None
            ):
                raise StorageError(StorageCode.CONFLICT)
            if isinstance(source, DocumentNoteSource):
                ids = set(source.documents)
                found = await session.scalars(
                    select(StudyDocument.id).where(
                        StudyDocument.owner_id == owner,
                        StudyDocument.id.in_(ids),
                        StudyDocument.status == "ready",
                    )
                )
                if set(found) != ids:
                    raise StorageError(StorageCode.NOT_FOUND)
            elif isinstance(source, LessonNoteSource):
                if (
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
            elif not any(topic.id == source.topic for topic in MVP_CURRICULUM.topics):
                raise StorageError(StorageCode.NOT_FOUND)
            identifier, stamp = uuid4(), now()
            await study_capacity(session, owner)
            session.add_all(
                (
                    NoteCommand(
                        id=identifier, owner_id=owner, key=key, payload=payload, digest=digest
                    ),
                    Job(
                        id=identifier,
                        operation_id=identifier,
                        owner_id=owner,
                        memory_epoch=learner.memory_epoch,
                        kind=JobKind.NOTE,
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

    async def _job(self, session: AsyncSession, owner: UUID, identifier: UUID) -> Job:
        job = await session.scalar(
            select(Job).where(
                Job.id == identifier,
                Job.owner_id == owner,
                Job.kind == JobKind.NOTE,
            )
        )
        if job is None:
            raise StorageError(StorageCode.NOT_FOUND)
        return job

    async def status(self, owner: UUID, identifier: UUID) -> TutorJobView:
        async with self._read() as session:
            return TutorJobView(
                id=identifier, state=(await self._job(session, owner, identifier)).state
            )

    async def pending(self, owner: UUID) -> tuple[TutorJobView, ...]:
        async with self._read() as session:
            jobs = await session.scalars(
                select(Job).where(
                    Job.owner_id == owner,
                    Job.kind == JobKind.NOTE,
                    Job.state.in_((JobState.QUEUED, JobState.RUNNING)),
                )
            )
            return tuple(TutorJobView(id=job.id, state=job.state) for job in jobs)

    async def cancel(self, owner: UUID, identifier: UUID) -> None:
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            job = await self._job(session, owner, identifier)
            if job.state == JobState.SUCCEEDED:
                raise StorageError(StorageCode.CONFLICT)
            await invalidate_note_commands(session, owner, identifier=identifier)

    async def work(self, lease: Lease) -> NoteSource:
        if lease.kind != JobKind.NOTE or active_lease.get() != lease:
            raise JobError("lease_lost")
        async with self._owned_write(lease.owner_id) as (session, _):
            command = await session.scalar(
                select(NoteCommand).where(
                    NoteCommand.owner_id == lease.owner_id,
                    NoteCommand.id == lease.job_id,
                )
            )
            if command is None or command.payload is None:
                raise JobError("lease_lost")
            return SOURCE.validate_python(command.payload)
