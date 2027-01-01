"""Checks invoked under the same transaction as each worker business write."""

from collections.abc import Awaitable, Callable
from contextvars import ContextVar

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from classroom.job_contracts import JobError, JobKind, JobState, Lease
from classroom.storage.models import Job, Learner

active_lease: ContextVar[Lease | None] = ContextVar("active_lease", default=None)
admission_probe: ContextVar[Callable[[], Awaitable[None]] | None] = ContextVar(
    "admission_probe", default=None
)
RESERVED_CONTEXT = "queued"


def lease_conditions(lease: Lease, timestamp):
    return (
        Job.id == lease.job_id,
        Job.owner_id == lease.owner_id,
        Job.kind == lease.kind,
        Job.lesson_id == lease.lesson_id,
        Job.state == "running",
        Job.lease_owner == lease.worker_id,
        Job.generation == lease.generation,
        Job.lease_until > timestamp,
    )


async def verify_fence(session: AsyncSession, learner: Learner, timestamp) -> None:
    lease = active_lease.get()
    if lease is None:
        return
    if learner.id != lease.owner_id:
        raise JobError("lease_lost")
    job = await session.scalar(
        select(Job).where(*lease_conditions(lease, timestamp)).with_for_update()
    )
    if job is None:
        raise JobError("lease_lost")
    require_job_access(job, learner)


def require_job_access(job: Job, learner: Learner) -> None:
    if job.kind != JobKind.CLEANUP:
        if learner.account_status != "active":
            raise JobError("inactive_account")
        if (
            job.kind not in (JobKind.DOCUMENT, JobKind.TUTOR, JobKind.NOTE, JobKind.VISUAL)
            and job.memory_epoch != learner.memory_epoch
        ):
            raise JobError("stale_epoch")


async def complete_study_job(session: AsyncSession, lease: Lease, timestamp) -> None:
    updated = await session.execute(
        update(Job)
        .where(*lease_conditions(lease, timestamp))
        .values(
            state=JobState.SUCCEEDED,
            lease_owner=None,
            lease_until=None,
            updated_at=timestamp,
        )
    )
    if updated.rowcount != 1:
        raise JobError("lease_lost")
