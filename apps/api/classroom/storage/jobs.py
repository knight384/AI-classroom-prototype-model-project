from datetime import timedelta
from uuid import UUID

from sqlalchemy import and_, case, or_, select, update

from classroom.job_contracts import JobError, JobKind, JobState, JobStatus, Lease
from classroom.storage.fencing import active_lease, lease_conditions
from classroom.storage.models import Job, Lesson
from classroom.storage.repository import Repository, as_utc, now, owned_lesson
from classroom.storage.study import StudyDocument

ACTIVE_STATES = (JobState.QUEUED, JobState.RUNNING)


class JobRepository(Repository):
    @property
    def sessions(self):
        return self._sessions

    async def status(self, owner: UUID, job_id: UUID) -> JobStatus:
        async with self._read() as session:
            job = await session.scalar(select(Job).where(Job.id == job_id, Job.owner_id == owner))
            if job is None:
                raise JobError("not_found")
            return JobStatus(
                job_id=job.id,
                lesson_id=job.lesson_id,
                kind=job.kind,
                state=job.state,
                attempts=job.attempts,
                scheduled_at=as_utc(job.scheduled_at),
                failure=job.failure,
            )

    async def claim(
        self, worker: str, lease_seconds: float, *, kind: JobKind | None = None
    ) -> Lease | None:
        async with self._transaction() as session:
            timestamp = now()
            postgres = session.get_bind().dialect.name == "postgresql"
            exhausted = (
                select(Job.id)
                .where(
                    Job.state == JobState.RUNNING,
                    Job.lease_until <= timestamp,
                    Job.attempts >= Job.max_attempts,
                )
                .limit(64)
            )
            if kind is not None:
                exhausted = exhausted.where(Job.kind == kind)
            if postgres:
                exhausted = exhausted.with_for_update(skip_locked=True)
            published = (
                select(Lesson.id)
                .where(
                    Lesson.id == Job.lesson_id,
                    Lesson.owner_id == Job.owner_id,
                    Lesson.status.in_(("published", "submitted", "completed")),
                )
                .exists()
            )
            scored = (
                select(Lesson.id)
                .where(
                    Lesson.id == Job.lesson_id,
                    Lesson.owner_id == Job.owner_id,
                    Lesson.status == "completed",
                )
                .exists()
            )
            pending = (
                select(Lesson.id)
                .where(
                    Lesson.owner_id == Job.owner_id,
                    Lesson.checkpoint_cleanup_pending.is_(True),
                )
                .exists()
            )
            effects_committed = or_(
                and_(Job.kind == JobKind.PREPARE, published),
                and_(Job.kind == JobKind.RESUME, scored),
                and_(Job.kind == JobKind.CLEANUP, ~pending),
            )
            expired_ids = tuple(await session.scalars(exhausted))
            expired_documents = select(Job.operation_id).where(
                Job.id.in_(expired_ids),
                Job.kind == JobKind.DOCUMENT,
                Job.owner_id == StudyDocument.owner_id,
            )
            await session.execute(
                update(StudyDocument)
                .where(
                    StudyDocument.id.in_(expired_documents),
                    StudyDocument.status != "ready",
                )
                .values(status="failed")
            )
            await session.execute(
                update(Job)
                .where(Job.id.in_(expired_ids))
                .values(
                    state=case((effects_committed, JobState.SUCCEEDED), else_=JobState.FAILED),
                    failure=case((effects_committed, None), else_="attempts_exhausted"),
                    lease_owner=None,
                    lease_until=None,
                    updated_at=timestamp,
                )
            )
            eligible = and_(
                Job.attempts < Job.max_attempts,
                or_(
                    and_(Job.state == JobState.QUEUED, Job.scheduled_at <= timestamp),
                    and_(Job.state == JobState.RUNNING, Job.lease_until <= timestamp),
                ),
            )
            if kind is not None:
                eligible = and_(eligible, Job.kind == kind)
            candidate = (
                select(Job.id)
                .where(eligible)
                .order_by(Job.scheduled_at, Job.created_at, Job.id)
                .limit(1)
            )
            if postgres:
                candidate = candidate.with_for_update(skip_locked=True)
            row = await session.scalar(
                update(Job)
                .where(Job.id == candidate.scalar_subquery(), eligible)
                .values(
                    state=JobState.RUNNING,
                    lease_owner=worker,
                    lease_until=timestamp + timedelta(seconds=lease_seconds),
                    generation=Job.generation + 1,
                    attempts=Job.attempts + 1,
                    updated_at=timestamp,
                    failure=None,
                )
                .returning(Job)
            )
            if row is None:
                return None
            return Lease(
                row.id,
                row.owner_id,
                row.lesson_id,
                JobKind(row.kind),
                worker,
                row.generation,
                row.attempts,
                row.max_attempts,
                as_utc(row.created_at),
            )

    async def authorize(self, lease: Lease) -> str | None:
        if active_lease.get() != lease:
            raise JobError("lease_lost")
        async with self._owned_write(lease.owner_id) as (session, _):
            if lease.lesson_id is None:
                return None
            lesson = await owned_lesson(session, lease.owner_id, lease.lesson_id)
            return lesson.topic_id

    async def renew(self, lease: Lease, lease_seconds: float) -> None:
        async with self._transaction() as session:
            timestamp = now()
            updated = await session.execute(
                update(Job)
                .where(*lease_conditions(lease, timestamp))
                .values(
                    lease_until=timestamp + timedelta(seconds=lease_seconds),
                    updated_at=timestamp,
                )
            )
            if updated.rowcount != 1:
                raise JobError("lease_lost")

    async def finish(
        self,
        lease: Lease,
        state: JobState,
        failure: str | None = None,
        *,
        delay: float = 0,
    ) -> None:
        if state not in {
            JobState.QUEUED,
            JobState.SUCCEEDED,
            JobState.FAILED,
            JobState.RECOVERY_REQUIRED,
        }:
            raise ValueError("Invalid job outcome")
        async with self._transaction() as session:
            timestamp = now()
            values = dict(
                state=state,
                failure=failure,
                lease_owner=None,
                lease_until=None,
                updated_at=timestamp,
            )
            if state == JobState.QUEUED:
                values["scheduled_at"] = timestamp + timedelta(seconds=delay)
            updated = await session.execute(
                update(Job).where(*lease_conditions(lease, timestamp)).values(**values)
            )
            if updated.rowcount != 1:
                raise JobError("lease_lost")
            if lease.kind == JobKind.DOCUMENT:
                operation = (
                    select(Job.operation_id)
                    .where(Job.id == lease.job_id, Job.owner_id == lease.owner_id)
                    .scalar_subquery()
                )
                await session.execute(
                    update(StudyDocument)
                    .where(
                        StudyDocument.id == operation,
                        StudyDocument.owner_id == lease.owner_id,
                        StudyDocument.status != "ready",
                    )
                    .values(status="queued" if state == JobState.QUEUED else "failed")
                )
