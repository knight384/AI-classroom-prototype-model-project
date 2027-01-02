"""Count the existing job reservations under the caller's learner lock, after replay."""

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from classroom.job_contracts import JobError, JobState
from classroom.storage.models import Job

ACTIVE_STATES = (JobState.QUEUED, JobState.RUNNING)


async def require_capacity(session: AsyncSession, owner: UUID, limit: int) -> None:
    count = await session.scalar(
        select(func.count())
        .select_from(Job)
        .where(Job.owner_id == owner, Job.state.in_(ACTIVE_STATES))
    )
    if count is None:
        raise JobError("storage_unavailable")
    if count >= limit:
        raise JobError("queue_full")


async def study_capacity(session: AsyncSession, owner: UUID) -> None:
    limit = session.info.get("study_queue_limit")
    if limit is not None:
        await require_capacity(session, owner, limit)
