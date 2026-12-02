"""Atomic command acceptance from a verified principal."""

import hashlib
import json
import re
from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from classroom.adaptive.catalog import MVP_CURRICULUM
from classroom.auth import Principal
from classroom.config import Settings
from classroom.domain.assessment import StudentAnswer
from classroom.job_contracts import CommandReceipt, JobError, JobKind, JobState
from classroom.storage.assessment import accept_submission
from classroom.storage.fencing import RESERVED_CONTEXT
from classroom.storage.jobs import ACTIVE_STATES
from classroom.storage.memory import advance_epoch
from classroom.storage.models import IdempotencyRecord, Job, Learner, Lesson, Topic
from classroom.storage.repository import Repository, now, owned_lesson
from classroom.workflow.contracts import SCHEMA_VERSION

_TOKEN = re.compile(r"[A-Za-z0-9_.:-]{1,128}")
_TOPICS = frozenset(topic.id for topic in MVP_CURRICULUM.topics)


def _digest(value: object) -> str:
    packed = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(packed.encode("utf-8")).hexdigest()


class ClassroomCommands(Repository):
    def __init__(self, sessions, settings: Settings | None = None):
        super().__init__(sessions)
        config = settings or Settings()
        self._max_attempts = config.worker_max_attempts
        self._owner_limit = config.worker_owner_queue_limit

    async def prepare(self, principal: Principal, topic_id: str, token: str) -> CommandReceipt:
        if topic_id not in _TOPICS:
            raise JobError("invalid_input")
        return await self._schedule(principal, JobKind.PREPARE, None, token, topic_id=topic_id)

    async def submit(
        self, principal: Principal, lesson_id: UUID, answers: tuple[StudentAnswer, ...], token: str
    ) -> CommandReceipt:
        if not isinstance(lesson_id, UUID) or not 1 <= len(answers) <= 5:
            raise JobError("invalid_input")
        return await self._schedule(principal, JobKind.RESUME, lesson_id, token, answers=answers)

    async def clear_memory(self, principal: Principal, token: str) -> CommandReceipt:
        return await self._schedule(principal, JobKind.CLEANUP, None, token)

    async def _schedule(
        self,
        principal: Principal,
        kind: JobKind,
        lesson_id: UUID | None,
        token: str,
        *,
        topic_id: str | None = None,
        answers: tuple[StudentAnswer, ...] = (),
    ) -> CommandReceipt:
        if not isinstance(principal, Principal) or not isinstance(principal.learner_id, UUID):
            raise JobError("unauthenticated")
        if not isinstance(token, str) or not _TOKEN.fullmatch(token):
            raise JobError("invalid_input")
        owner = principal.learner_id
        scope = str(lesson_id) if lesson_id else "learner"
        token_digest = _digest(token)
        request_digest = _digest(
            [topic_id, sorted((str(item.question_id), item.selected_option_id) for item in answers)]
        )
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise JobError("inactive_account")
            key = (owner, kind.value, scope, token_digest)
            previous = await session.get(IdempotencyRecord, key)
            if previous is not None:
                if previous.request_digest != request_digest:
                    raise JobError("conflict")
                job = await session.get(Job, previous.job_id)
                assert job is not None
                return CommandReceipt(job_id=job.id, lesson_id=job.lesson_id)
            timestamp = now()
            operation_id = uuid4()
            job = None
            terminal = False
            memory_epoch = learner.memory_epoch
            if kind == JobKind.RESUME:
                assert lesson_id is not None
                accepted = await accept_submission(session, learner, lesson_id, answers)
                operation_id = accepted.id
                lesson = await owned_lesson(session, owner, lesson_id)
                terminal = lesson.status == "completed"
                memory_epoch = lesson.memory_epoch
                job = await session.scalar(
                    select(Job).where(
                        Job.owner_id == owner,
                        Job.kind == kind,
                        Job.operation_id == operation_id,
                    )
                )
            if job is None:
                if not terminal:
                    await self._require_capacity(session, learner)
                if kind == JobKind.PREPARE:
                    assert topic_id is not None
                    if await session.get(Topic, topic_id) is None:
                        raise JobError("catalog_unavailable")
                    lesson_id = operation_id
                    session.add(
                        Lesson(
                            id=lesson_id,
                            owner_id=owner,
                            topic_id=topic_id,
                            status="created",
                            graph_version=SCHEMA_VERSION,
                            memory_epoch=learner.memory_epoch,
                            context_digest=RESERVED_CONTEXT,
                            checkpoint_cleanup_pending=False,
                            created_at=timestamp,
                            updated_at=timestamp,
                        )
                    )
                    await session.flush()
                if kind == JobKind.CLEANUP:
                    memory_epoch = await advance_epoch(session, learner)
                job = Job(
                    id=uuid4(),
                    owner_id=owner,
                    lesson_id=lesson_id,
                    kind=kind,
                    operation_id=operation_id,
                    state=JobState.SUCCEEDED if terminal else JobState.QUEUED,
                    scheduled_at=timestamp,
                    attempts=0,
                    max_attempts=self._max_attempts,
                    generation=0,
                    memory_epoch=memory_epoch,
                    created_at=timestamp,
                    updated_at=timestamp,
                )
                session.add(job)
                await session.flush()
            session.add(
                IdempotencyRecord(
                    owner_id=owner,
                    operation=kind,
                    scope=scope,
                    token_digest=token_digest,
                    request_digest=request_digest,
                    job_id=job.id,
                    created_at=timestamp,
                )
            )
            return CommandReceipt(job_id=job.id, lesson_id=job.lesson_id)

    async def _require_capacity(self, session: AsyncSession, learner: Learner) -> None:
        count = await session.scalar(
            select(func.count())
            .select_from(Job)
            .where(
                Job.owner_id == learner.id,
                Job.state.in_(ACTIVE_STATES),
            )
        )
        if count is not None and count >= self._owner_limit:
            raise JobError("queue_full")
