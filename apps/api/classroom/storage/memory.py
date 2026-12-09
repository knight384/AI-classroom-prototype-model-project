from datetime import datetime
from typing import Literal
from uuid import UUID, uuid5

from sqlalchemy import case, delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from classroom.agents.contracts import AgentExecutionMetadata
from classroom.domain.assessment import MisconceptionObservation
from classroom.domain.lesson import PreviousMisconception, RecallCandidate
from classroom.storage.adaptation import eligible_evidence, late_evidence_concepts
from classroom.storage.contracts import MemoryObservation, StorageCode, StorageError
from classroom.storage.models import (
    Answer,
    Assessment,
    Learner,
    Lesson,
    Observation,
    Question,
    Quiz,
    RetestTarget,
    Submission,
)
from classroom.storage.repository import Repository, as_utc, now, owned_lesson, require_current


async def add_observations(
    session: AsyncSession,
    lesson: Lesson,
    submission: Submission,
    observations: tuple[MisconceptionObservation, ...],
    metadata: AgentExecutionMetadata | None,
    timestamp: datetime,
) -> None:
    model = metadata.requests[-1].model if metadata and metadata.requests else None
    superseded = await late_evidence_concepts(
        session, lesson, submission, {item.evidence.concept_id for item in observations}
    )
    session.add_all(
        Observation(
            id=uuid5(submission.id, str(item.evidence.question_id)),
            owner_id=lesson.owner_id,
            lesson_id=lesson.id,
            submission_id=submission.id,
            question_id=item.evidence.question_id,
            concept_id=item.evidence.concept_id,
            memory_epoch=lesson.memory_epoch,
            note=item.possible_misconception,
            status="resolved" if item.evidence.concept_id in superseded else "unresolved",
            resolved_at=timestamp if item.evidence.concept_id in superseded else None,
            model_id=model,
            prompt_version=metadata.prompt_version if metadata else None,
            created_at=timestamp,
            updated_at=timestamp,
        )
        for item in observations
    )


def _memory(row: Observation) -> MemoryObservation:
    return MemoryObservation.model_validate(row, from_attributes=True).model_copy(
        update={
            "created_at": as_utc(row.created_at),
            "updated_at": as_utc(row.updated_at),
            "resolved_at": as_utc(row.resolved_at) if row.resolved_at else None,
        }
    )


async def _owned_observation(
    session: AsyncSession, owner: UUID, observation_id: UUID
) -> Observation:
    row = await session.scalar(
        select(Observation).where(Observation.id == observation_id, Observation.owner_id == owner)
    )
    if row is None:
        raise StorageError(StorageCode.NOT_FOUND)
    return row


async def advance_epoch(session: AsyncSession, learner: Learner) -> int:
    owner = learner.id
    from classroom.storage.card_generation import invalidate_batches
    from classroom.storage.checklists import withdraw_checklists

    learner.memory_epoch += 1
    await invalidate_batches(session, owner)
    await withdraw_checklists(session, owner)
    timestamp = now()
    await session.execute(delete(Observation).where(Observation.owner_id == owner))
    await session.execute(
        update(Assessment)
        .where(Assessment.owner_id == owner, Assessment.feedback_status != "not_needed")
        .values(feedback=[], feedback_failure=None, feedback_status="cleared")
    )
    await session.execute(update(Quiz).where(Quiz.owner_id == owner).values(learner_content={}))
    await session.execute(
        update(Lesson)
        .where(Lesson.owner_id == owner, Lesson.status != "completed")
        .values(status="invalidated", updated_at=timestamp)
    )
    await session.execute(
        update(Lesson)
        .where(Lesson.owner_id == owner, Lesson.checkpoint_purged_at.is_(None))
        .values(checkpoint_cleanup_pending=True)
    )
    return learner.memory_epoch


class MemoryRepository(Repository):
    async def get_epoch(self, owner: UUID) -> int:
        async with self._read() as session:
            learner = await session.get(Learner, owner)
            if learner is None:
                raise StorageError(StorageCode.NOT_FOUND)
            return learner.memory_epoch

    async def list_observations(
        self,
        owner: UUID,
        *,
        concept_id: str | None = None,
        status: Literal["unresolved", "resolved"] | None = None,
        limit: int = 20,
    ) -> tuple[MemoryObservation, ...]:
        if type(limit) is not int or not 1 <= limit <= 50:
            raise StorageError(StorageCode.INVALID_INPUT)
        async with self._read() as session:
            if await session.get(Learner, owner) is None:
                raise StorageError(StorageCode.NOT_FOUND)
            query = (
                select(Observation)
                .join(Learner, Learner.id == Observation.owner_id)
                .where(
                    Observation.owner_id == owner, Observation.memory_epoch == Learner.memory_epoch
                )
            )
            if concept_id is not None:
                query = query.where(Observation.concept_id == concept_id)
            if status is not None:
                query = query.where(Observation.status == status)
            query = query.order_by(Observation.created_at.desc(), Observation.id.desc()).limit(
                limit
            )
            return tuple(_memory(item) for item in (await session.scalars(query)).all())

    async def recall(
        self, owner: UUID, *, direct: tuple[str, ...], related: tuple[str, ...]
    ) -> tuple[int, tuple[RecallCandidate, ...]]:
        async with self._read() as session:
            learner = await session.get(Learner, owner)
            if learner is None:
                raise StorageError(StorageCode.NOT_FOUND)
            eligible = set(direct) | set(related)
            ranking = case((Observation.concept_id.in_(direct), 0), else_=1)
            result = await session.execute(
                eligible_evidence()
                .join(Learner, Learner.id == Observation.owner_id)
                .where(
                    Observation.owner_id == owner,
                    Observation.memory_epoch == learner.memory_epoch,
                    Observation.memory_epoch == Learner.memory_epoch,
                    Observation.concept_id.in_(eligible),
                )
                .order_by(ranking, Observation.created_at.desc(), Observation.id.desc())
                .limit(3)
            )
            return learner.memory_epoch, tuple(
                RecallCandidate(
                    observation_id=note.id,
                    misconception=PreviousMisconception(concept_id=note.concept_id, note=note.note),
                    original_stem=question.stem,
                    original_options=tuple(item["text"] for item in question.options),
                )
                for note, question in result.all()
            )

    async def bind_retest(
        self, owner: UUID, lesson_id: UUID, question_id: UUID, observation_id: UUID
    ) -> None:
        """Bind a trusted, explicit target before answer acceptance; selection is deferred."""
        async with self._owned_write(owner) as (session, learner):
            lesson = await owned_lesson(session, owner, lesson_id)
            require_current(lesson, learner)
            observed = await _owned_observation(session, owner, observation_id)
            if observed.memory_epoch != learner.memory_epoch:
                raise StorageError(StorageCode.STALE_EPOCH)
            existing = await session.get(RetestTarget, (lesson_id, question_id))
            if existing is not None:
                if existing.observation_id != observation_id:
                    raise StorageError(StorageCode.CONFLICT)
                return
            quiz = await session.get(Quiz, lesson.id)
            if quiz is not None and quiz.learner_content.get("adaptation") is not None:
                raise StorageError(StorageCode.INVALID_INPUT)
            question = await session.get(Question, (lesson_id, question_id))
            if (
                lesson.status != "published"
                or observed.status != "unresolved"
                or observed.lesson_id == lesson_id
                or question is None
                or question.concept_id != observed.concept_id
            ):
                raise StorageError(StorageCode.INVALID_INPUT)
            session.add(
                RetestTarget(
                    lesson_id=lesson_id,
                    question_id=question_id,
                    owner_id=owner,
                    observation_id=observation_id,
                    concept_id=observed.concept_id,
                    memory_epoch=learner.memory_epoch,
                )
            )

    async def resolve(
        self, owner: UUID, observation_id: UUID, lesson_id: UUID, question_id: UUID
    ) -> MemoryObservation:
        async with self._owned_write(owner) as (session, learner):
            observed = await _owned_observation(session, owner, observation_id)
            lesson = await owned_lesson(session, owner, lesson_id)
            require_current(lesson, learner)
            if observed.memory_epoch != learner.memory_epoch:
                raise StorageError(StorageCode.STALE_EPOCH)
            target = await session.get(RetestTarget, (lesson_id, question_id))
            if target is None or target.owner_id != owner or target.observation_id != observed.id:
                raise StorageError(StorageCode.INVALID_INPUT)
            latest = await session.scalar(
                select(Submission).where(
                    Submission.owner_id == owner, Submission.lesson_id == lesson_id
                )
            )
            origin = await session.get(Submission, observed.submission_id)
            if (
                latest is None
                or origin is None
                or as_utc(latest.accepted_at) <= as_utc(origin.accepted_at)
            ):
                raise StorageError(StorageCode.INVALID_INPUT)
            answer = await session.get(Answer, (latest.id, question_id))
            if answer is None or not answer.is_correct:
                raise StorageError(StorageCode.INVALID_INPUT)
            if observed.status == "resolved":
                if target.resolution_submission_id != latest.id:
                    raise StorageError(StorageCode.CONFLICT)
                return _memory(observed)
            timestamp = now()
            target.resolution_submission_id = latest.id
            observed.status = "resolved"
            observed.updated_at = timestamp
            observed.resolved_at = timestamp
            return _memory(observed)

    async def advance_epoch(self, owner: UUID) -> int:
        """Invalidate recall and active lessons; pending checkpoint deletion is tracked."""
        async with self._owned_write(owner) as (session, learner):
            return await advance_epoch(session, learner)

    async def pending_checkpoint_cleanup(self, owner: UUID) -> tuple[UUID, ...]:
        async with self._read() as session:
            if await session.get(Learner, owner) is None:
                raise StorageError(StorageCode.NOT_FOUND)
            return tuple(
                (
                    await session.scalars(
                        select(Lesson.id)
                        .where(
                            Lesson.owner_id == owner, Lesson.checkpoint_cleanup_pending.is_(True)
                        )
                        .order_by(Lesson.created_at, Lesson.id)
                        .limit(50)
                    )
                ).all()
            )

    async def checkpoint_purged(self, owner: UUID, lesson_id: UUID) -> None:
        async with self._owned_write(owner) as (session, learner):
            lesson = await owned_lesson(session, owner, lesson_id)
            if lesson.memory_epoch >= learner.memory_epoch:
                raise StorageError(StorageCode.INVALID_INPUT)
            lesson.checkpoint_cleanup_pending = False
            lesson.checkpoint_purged_at = now()

    async def requeue_checkpoint_cleanup(self, owner: UUID, lesson_id: UUID) -> None:
        async with self._owned_write(owner) as (session, learner):
            lesson = await owned_lesson(session, owner, lesson_id)
            if lesson.memory_epoch >= learner.memory_epoch:
                raise StorageError(StorageCode.INVALID_INPUT)
            lesson.checkpoint_cleanup_pending = True
            lesson.checkpoint_purged_at = None
