"""Owner-scoped persistence for tutor generation commands."""

import hashlib
import json
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import JSON, ForeignKey, String, UniqueConstraint, delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from classroom.characters.teaching import snapshot, validate
from classroom.job_contracts import JobError, JobKind, JobState, Lease
from classroom.storage.capacity import study_capacity
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.fencing import active_lease
from classroom.storage.models import Base, Job
from classroom.storage.repository import Repository, now
from classroom.storage.tutor import MAX_TURNS, owned_turns
from classroom.tutor_contracts import TeachingSnapshot, TutorJobView, TutorQuestion

MAX_COMMANDS = 200


class TutorCommand(Base):
    __tablename__ = "tutor_commands"
    __table_args__ = (
        UniqueConstraint("owner_id", "conversation_id", "key", name="uq_tutor_command_key"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("learners.id"))
    conversation_id: Mapped[UUID]
    key: Mapped[str] = mapped_column(String(128))
    digest: Mapped[str] = mapped_column(String(64))
    payload: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


async def invalidate_commands(
    session: AsyncSession,
    owner: UUID,
    *,
    identifier: UUID | None = None,
    conversation: UUID | None = None,
    document: UUID | None = None,
) -> None:
    query = select(TutorCommand).where(TutorCommand.owner_id == owner)
    if identifier is not None:
        query = query.where(TutorCommand.id == identifier)
    if conversation is not None:
        query = query.where(TutorCommand.conversation_id == conversation)
    candidates = await session.scalars(query)
    invalidated = []
    for command in candidates:
        if command.payload is None:
            continue
        if document is None or str(document) in command.payload["documents"]:
            command.payload = None
            invalidated.append(command.id)
    if invalidated:
        await session.execute(
            delete(Job).where(
                Job.id.in_(invalidated), Job.kind == JobKind.TUTOR, Job.owner_id == owner
            )
        )


def fingerprint(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


class TutorJobRepository(Repository):
    async def accept(
        self,
        owner: UUID,
        conversation: UUID,
        key: str,
        question: TutorQuestion,
        attempts: int,
        *,
        max_receipts: int = MAX_COMMANDS,
    ) -> TutorJobView:
        from classroom.storage.study import StudyDocument

        payload = question.model_dump(mode="json", exclude_none=True)
        payload["documents"] = sorted(set(payload["documents"]))

        async with self._owned_write(owner) as (session, learner):
            _, turns = await owned_turns(session, owner, conversation)
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            existing = await session.scalar(
                select(TutorCommand).where(
                    TutorCommand.owner_id == owner,
                    TutorCommand.conversation_id == conversation,
                    TutorCommand.key == key,
                )
            )
            if existing is not None:
                if existing.payload and "profile" in existing.payload:
                    payload["profile"] = existing.payload["profile"]
                if existing.digest != fingerprint(payload):
                    raise StorageError(StorageCode.CONFLICT)
                return await self._status(session, owner, conversation, existing.id)
            if len(turns) >= MAX_TURNS:
                raise StorageError(StorageCode.CONFLICT)
            if (
                await session.scalar(
                    select(func.count())
                    .select_from(TutorCommand)
                    .where(TutorCommand.owner_id == owner)
                )
                >= max_receipts
            ):
                raise StorageError(StorageCode.CONFLICT)
            if (
                await session.scalar(
                    select(Job.id)
                    .join(TutorCommand, Job.id == TutorCommand.id)
                    .where(
                        Job.owner_id == owner,
                        Job.kind == JobKind.TUTOR,
                        TutorCommand.conversation_id == conversation,
                        Job.state.in_((JobState.QUEUED, JobState.RUNNING)),
                    )
                    .limit(1)
                )
                is not None
            ):
                raise StorageError(StorageCode.CONFLICT)
            ids = set(question.documents)
            if ids:
                ready = await session.scalars(
                    select(StudyDocument.id).where(
                        StudyDocument.owner_id == owner,
                        StudyDocument.id.in_(ids),
                        StudyDocument.status == "ready",
                    )
                )
                if set(ready) != ids:
                    raise StorageError(StorageCode.NOT_FOUND)
            if question.guide:
                payload["profile"] = snapshot(question.guide).model_dump(mode="json")
            identifier, stamp = uuid4(), now()
            await study_capacity(session, owner)
            session.add_all(
                (
                    TutorCommand(
                        id=identifier,
                        owner_id=owner,
                        conversation_id=conversation,
                        key=key,
                        digest=fingerprint(payload),
                        payload=payload,
                    ),
                    Job(
                        id=identifier,
                        owner_id=owner,
                        operation_id=identifier,
                        memory_epoch=learner.memory_epoch,
                        kind=JobKind.TUTOR,
                        state=JobState.QUEUED,
                        attempts=0,
                        max_attempts=attempts,
                        generation=0,
                        created_at=stamp,
                        scheduled_at=stamp,
                        updated_at=stamp,
                    ),
                )
            )
            return TutorJobView(id=identifier, state=JobState.QUEUED)

    async def _status(
        self, session: AsyncSession, owner: UUID, conversation: UUID, identifier: UUID
    ) -> TutorJobView:
        state = await session.scalar(
            select(Job.state)
            .join(TutorCommand, Job.id == TutorCommand.id)
            .where(
                Job.id == identifier,
                Job.owner_id == owner,
                Job.kind == JobKind.TUTOR,
                TutorCommand.owner_id == owner,
                TutorCommand.conversation_id == conversation,
            )
        )
        if state is None:
            raise StorageError(StorageCode.NOT_FOUND)
        return TutorJobView(id=identifier, state=JobState(state))

    async def status(self, owner: UUID, conversation: UUID, identifier: UUID) -> TutorJobView:
        async with self._read() as session:
            await owned_turns(session, owner, conversation)
            return await self._status(session, owner, conversation, identifier)

    async def pending(self, owner: UUID, conversation: UUID) -> tuple[TutorJobView, ...]:
        async with self._read() as session:
            await owned_turns(session, owner, conversation)
            rows = await session.execute(
                select(Job.id, Job.state)
                .join(
                    TutorCommand,
                    Job.id == TutorCommand.id,
                )
                .where(
                    Job.kind == JobKind.TUTOR,
                    Job.owner_id == owner,
                    TutorCommand.owner_id == owner,
                    TutorCommand.conversation_id == conversation,
                    Job.state.in_((JobState.QUEUED, JobState.RUNNING)),
                )
            )
            return tuple(
                TutorJobView(id=identifier, state=JobState(state)) for identifier, state in rows
            )

    async def work(self, lease: Lease) -> tuple[UUID, str, TutorQuestion]:
        if active_lease.get() != lease or lease.kind != JobKind.TUTOR:
            raise JobError("lease_lost")
        async with self._owned_write(lease.owner_id) as (session, _):
            command = await session.scalar(
                select(TutorCommand).where(
                    TutorCommand.id == lease.job_id,
                    TutorCommand.owner_id == lease.owner_id,
                )
            )
            if command is None or command.payload is None:
                raise JobError("lease_lost")
            try:
                data = command.payload.copy()
                if fingerprint(data) != command.digest:
                    raise ValueError("Inconsistent request")
                profile = data.pop("profile", None)
                question = TutorQuestion.model_validate(data)
                if profile is not None:
                    if not question.guide:
                        raise ValueError("Missing guide")
                    question._snapshot = TeachingSnapshot.model_validate(profile)
                    validate(question.guide, question._snapshot)
            except ValueError:
                raise JobError("invalid_tutor_evidence") from None
            return command.conversation_id, command.key, question
