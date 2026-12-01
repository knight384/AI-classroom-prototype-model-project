from datetime import datetime
from uuid import UUID

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from classroom.domain.assessment import reused_retest
from classroom.domain.lesson import StudentLearningContext
from classroom.storage.contracts import RetestOutcome, StorageCode, StorageError
from classroom.storage.models import (
    Answer,
    Assessment,
    Lesson,
    Observation,
    Question,
    Quiz,
    RetestTarget,
    Submission,
)
from classroom.storage.repository import as_utc


def _adaptive_quiz():
    return Quiz.learner_content["adaptation"]["includes_targeted_retest"].as_boolean().is_(True)


async def adaptive_target(session: AsyncSession, lesson: Lesson) -> RetestTarget | None:
    return await session.scalar(
        select(RetestTarget)
        .join(Quiz, Quiz.lesson_id == RetestTarget.lesson_id)
        .where(
            RetestTarget.lesson_id == lesson.id,
            RetestTarget.owner_id == lesson.owner_id,
            RetestTarget.memory_epoch == lesson.memory_epoch,
            _adaptive_quiz(),
        )
    )


def eligible_evidence():
    return (
        select(Observation, Question)
        .join(
            Question,
            and_(
                Question.lesson_id == Observation.lesson_id,
                Question.id == Observation.question_id,
            ),
        )
        .join(
            Answer,
            and_(
                Answer.submission_id == Observation.submission_id,
                Answer.question_id == Observation.question_id,
            ),
        )
        .join(Assessment, Assessment.submission_id == Observation.submission_id)
        .where(
            Observation.status == "unresolved",
            Answer.is_correct.is_(False),
            Answer.selected_option_id != Question.correct_option_id,
            Assessment.completed_at.is_not(None),
        )
    )


async def validate_recalled_evidence(
    session: AsyncSession, owner: UUID, context: StudentLearningContext
) -> None:
    recall = context.adaptive_recall
    if recall is None or not recall.observation_ids:
        return
    rows = (
        await session.execute(
            eligible_evidence().where(
                Observation.owner_id == owner,
                Observation.memory_epoch == recall.memory_epoch,
                Observation.id.in_(recall.observation_ids),
            )
        )
    ).all()
    evidence = {note.id: (note, question) for note, question in rows}
    if len(evidence) != len(recall.observation_ids):
        raise StorageError(StorageCode.INVALID_INPUT)
    for observation_id, memory in zip(
        recall.observation_ids, context.previous_misconceptions, strict=True
    ):
        note, _ = evidence[observation_id]
        if note.concept_id != memory.concept_id or note.note != memory.note:
            raise StorageError(StorageCode.INVALID_INPUT)
    primary = recall.primary_target
    if primary is not None:
        _, original = evidence[primary.observation_id]
        if (
            original.stem != primary.original_stem
            or tuple(item["text"] for item in original.options) != primary.original_options
        ):
            raise StorageError(StorageCode.INVALID_INPUT)


async def bind_adaptive_target(
    session: AsyncSession, lesson: Lesson, question: Question, observation_id: UUID
) -> None:
    row = (
        await session.execute(
            eligible_evidence().where(
                Observation.id == observation_id,
                Observation.owner_id == lesson.owner_id,
                Observation.memory_epoch == lesson.memory_epoch,
                Observation.concept_id == question.concept_id,
                Observation.lesson_id != lesson.id,
            )
        )
    ).one_or_none()
    if row is None:
        raise StorageError(StorageCode.INVALID_INPUT)
    _, original = row
    if reused_retest(
        question.stem,
        tuple(item["text"] for item in question.options),
        original.stem,
        tuple(item["text"] for item in original.options),
    ):
        raise StorageError(StorageCode.INVALID_INPUT)
    session.add(
        RetestTarget(
            lesson_id=lesson.id,
            question_id=question.id,
            owner_id=lesson.owner_id,
            observation_id=observation_id,
            concept_id=question.concept_id,
            memory_epoch=lesson.memory_epoch,
        )
    )


async def retest_outcome(
    session: AsyncSession, lesson: Lesson, submission: Submission, record: Assessment
) -> RetestOutcome | None:
    if record.completed_at is None:
        return None
    quiz = await session.get(Quiz, lesson.id)
    if quiz is None or quiz.learner_content.get("adaptation") is None:
        return None
    target = await adaptive_target(session, lesson)
    return RetestOutcome(
        includes_targeted_retest=target is not None,
        observation_resolved=target is not None
        and target.resolution_submission_id == submission.id,
        revision_may_help=record.correct_count < record.total_count,
    )


async def resolve_adaptive_retest(
    session: AsyncSession, lesson: Lesson, submission: Submission, timestamp: datetime
) -> None:
    target = await adaptive_target(session, lesson)
    if target is None:
        return
    answer = await session.get(Answer, (submission.id, target.question_id))
    if answer is None or answer.owner_id != lesson.owner_id or answer.lesson_id != lesson.id:
        raise StorageError(StorageCode.INCONSISTENT)
    if not answer.is_correct:
        return
    observation = await session.get(Observation, target.observation_id)
    if observation is None:
        raise StorageError(StorageCode.INCONSISTENT)
    origin = await session.get(Submission, observation.submission_id)
    if origin is None or as_utc(origin.accepted_at) >= as_utc(submission.accepted_at):
        raise StorageError(StorageCode.INCONSISTENT)
    if observation.status != "unresolved":
        return  # A different accepted retest already resolved this target.
    candidates = await session.scalars(
        select(Observation)
        .join(Submission, Submission.id == Observation.submission_id)
        .where(
            Observation.owner_id == lesson.owner_id,
            Observation.memory_epoch == lesson.memory_epoch,
            Observation.concept_id == target.concept_id,
            Observation.status == "unresolved",
            Submission.accepted_at <= submission.accepted_at,
            Submission.id != submission.id,
        )
    )
    for item in candidates:
        item.status = "resolved"
        item.updated_at = item.resolved_at = timestamp
    target.resolution_submission_id = submission.id


async def late_evidence_concepts(
    session: AsyncSession, lesson: Lesson, submission: Submission, concepts: set[str]
) -> set[str]:
    if not concepts:
        return set()
    # A qualifying newer retest may have committed while this older feedback was in flight.
    return set(
        (
            await session.scalars(
                select(RetestTarget.concept_id)
                .join(Submission, Submission.id == RetestTarget.resolution_submission_id)
                .join(Quiz, Quiz.lesson_id == RetestTarget.lesson_id)
                .where(
                    RetestTarget.owner_id == lesson.owner_id,
                    RetestTarget.memory_epoch == lesson.memory_epoch,
                    RetestTarget.concept_id.in_(concepts),
                    Submission.accepted_at >= submission.accepted_at,
                    Submission.id != submission.id,
                    _adaptive_quiz(),
                )
            )
        ).all()
    )
