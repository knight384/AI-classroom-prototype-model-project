from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from classroom.job_contracts import JobError
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.fencing import active_lease, admission_probe, verify_fence
from classroom.storage.models import Learner, Lesson


def now() -> datetime:
    return datetime.now(UTC)


def as_utc(value: datetime) -> datetime:
    # SQLite round-trips timezone-aware timestamps without an offset.
    return value.astimezone(UTC) if value.tzinfo is not None else value.replace(tzinfo=UTC)


async def owned_lesson(session: AsyncSession, owner: UUID, lesson_id: UUID) -> Lesson:
    row = await session.scalar(
        select(Lesson).where(Lesson.id == lesson_id, Lesson.owner_id == owner)
    )
    if row is None:
        raise StorageError(StorageCode.NOT_FOUND)
    return row


def require_current(lesson: Lesson, learner: Learner) -> None:
    if lesson.memory_epoch != learner.memory_epoch or lesson.status == "invalidated":
        raise StorageError(StorageCode.STALE_EPOCH)


class Repository:
    def __init__(self, sessions: async_sessionmaker[AsyncSession]) -> None:
        self._sessions = sessions

    @asynccontextmanager
    async def _read(self) -> AsyncIterator[AsyncSession]:
        try:
            async with self._sessions() as session:
                yield session
        except SQLAlchemyError:
            raise StorageError(StorageCode.UNAVAILABLE) from None

    @asynccontextmanager
    async def _transaction(self) -> AsyncIterator[AsyncSession]:
        try:
            async with self._sessions.begin() as session:
                yield session
        except IntegrityError:
            raise StorageError(StorageCode.CONFLICT) from None
        except SQLAlchemyError:
            raise StorageError(StorageCode.UNAVAILABLE) from None

    @asynccontextmanager
    async def _owned_write(
        self, owner: UUID, *, retention: bool = False
    ) -> AsyncIterator[tuple[AsyncSession, Learner]]:
        probe = admission_probe.get()
        if probe is not None:
            await probe()
        async with self._transaction() as session:
            # Take the PostgreSQL row lock or SQLite writer lock before reading.
            result = await session.execute(
                update(Learner).where(Learner.id == owner).values(memory_epoch=Learner.memory_epoch)
            )
            if result.rowcount != 1:
                raise StorageError(StorageCode.NOT_FOUND)
            learner = await session.get(Learner, owner)
            assert learner is not None
            await verify_fence(session, learner, now())
            # Serialize eligibility with the mutation. Leased cleanup has its own
            # explicit exception in verify_fence. Retention only removes data.
            if active_lease.get() is None and not retention and learner.account_status != "active":
                raise JobError("inactive_account")
            yield session, learner
