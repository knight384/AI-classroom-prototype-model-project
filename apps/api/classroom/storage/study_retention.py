"""Bounded study retention sweeps using the ordinary owner-locked deletion paths."""

from collections.abc import Awaitable, Callable
from datetime import datetime, timedelta

from sqlalchemy import select

from classroom.config import Settings
from classroom.job_contracts import JobKind, JobState
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.models import Job
from classroom.storage.note_jobs import invalidate_note_commands
from classroom.storage.notes import NoteRepository, StudyNote
from classroom.storage.repository import Repository, now
from classroom.storage.tutor import TutorConversation, TutorRepository
from classroom.storage.tutor_jobs import invalidate_commands


class StudyRetention(Repository):
    async def expire(self, config: Settings) -> None:
        stamp = now()
        if config.study_conversation_retention_days:
            await self._expire_conversations(
                stamp - timedelta(days=config.study_conversation_retention_days)
            )
        if config.study_note_retention_days:
            await self._expire_notes(stamp - timedelta(days=config.study_note_retention_days))
        if config.study_pending_generation_retention_hours:
            await self._expire_generation(
                stamp - timedelta(hours=config.study_pending_generation_retention_hours)
            )

    async def _expire_conversations(self, cutoff: datetime) -> None:
        async with self._read() as session:
            rows = (
                await session.execute(
                    select(TutorConversation.owner_id, TutorConversation.id)
                    .where(TutorConversation.updated_at <= cutoff)
                    .order_by(TutorConversation.updated_at, TutorConversation.id)
                    .limit(20)
                )
            ).all()
        repository = TutorRepository(self._sessions)
        await delete_expired(rows, repository.delete, cutoff)

    async def _expire_notes(self, cutoff: datetime) -> None:
        async with self._read() as session:
            rows = (
                await session.execute(
                    select(StudyNote.owner_id, StudyNote.id)
                    .where(StudyNote.deleted.is_(False), StudyNote.updated_at <= cutoff)
                    .order_by(StudyNote.updated_at, StudyNote.id)
                    .limit(20)
                )
            ).all()
        repository = NoteRepository(self._sessions)
        await delete_expired(rows, repository.delete, cutoff)

    async def _expire_generation(self, cutoff: datetime) -> None:
        query = select(Job.owner_id, Job.id).where(
            Job.kind.in_((JobKind.TUTOR, JobKind.NOTE)),
            Job.state.in_((JobState.QUEUED, JobState.RUNNING)),
            Job.created_at <= cutoff,
        )
        async with self._read() as session:
            rows = (await session.execute(query.order_by(Job.created_at, Job.id).limit(20))).all()
        for owner, identifier in rows:
            async with self._owned_write(owner, retention=True) as (session, _):
                # Recheck after taking the owner lock so a newly published result survives.
                job = await session.scalar(
                    select(Job)
                    .where(
                        Job.owner_id == owner,
                        Job.id == identifier,
                        Job.created_at <= cutoff,
                        Job.state.in_((JobState.QUEUED, JobState.RUNNING)),
                    )
                    .with_for_update()
                )
                if job is None:
                    continue
                if job.kind == JobKind.TUTOR:
                    await invalidate_commands(session, owner, identifier=identifier)
                elif job.kind == JobKind.NOTE:
                    await invalidate_note_commands(session, owner, identifier=identifier)


async def delete_expired(rows, delete: Callable[..., Awaitable[None]], cutoff: datetime) -> None:
    for owner, identifier in rows:
        try:
            await delete(owner, identifier, expired_before=cutoff)
        except StorageError as exc:
            if exc.code != StorageCode.NOT_FOUND:
                raise
