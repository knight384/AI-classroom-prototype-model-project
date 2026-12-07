"""Authoritative question evidence for private flashcard generation."""

from typing import Literal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from classroom.domain.lesson import DomainModel
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.models import Answer, Assessment, Learner, Lesson, Observation, Question


class MistakeCardSource(DomainModel):
    kind: Literal["mistake"]
    lesson: UUID
    question: UUID


class MisconceptionCardSource(MistakeCardSource):
    kind: Literal["misconception"]


async def assessment_excerpt(
    session: AsyncSession, owner: UUID, source: MistakeCardSource
) -> dict[str, str]:
    record = (
        await session.execute(
            select(Question, Answer)
            .join(
                Answer,
                (Answer.lesson_id == Question.lesson_id) & (Answer.question_id == Question.id),
            )
            .join(Assessment, Assessment.submission_id == Answer.submission_id)
            .join(Lesson, Lesson.id == Question.lesson_id)
            .join(Learner, Learner.id == Lesson.owner_id)
            .where(
                Question.lesson_id == source.lesson,
                Question.id == source.question,
                Answer.owner_id == owner,
                Assessment.owner_id == owner,
                Question.owner_id == owner,
                Lesson.owner_id == owner,
                Lesson.status == "completed",
                Lesson.memory_epoch == Learner.memory_epoch,
                Answer.is_correct.is_(False),
            )
        )
    ).one_or_none()
    if record is None:
        raise StorageError(StorageCode.NOT_FOUND)
    question, answer = record
    labels = {item["id"]: item["text"] for item in question.options}
    evidence = {
        "evidence_type": "verified incorrect answer",
        "concept": question.concept_id,
        "prompt": question.stem,
        "selected_answer": labels[answer.selected_option_id],
        "correct_answer": labels[question.correct_option_id],
    }
    if source.kind == "misconception":
        observation = await session.scalar(
            select(Observation).where(
                Observation.owner_id == owner,
                Observation.lesson_id == source.lesson,
                Observation.question_id == source.question,
                Observation.submission_id == answer.submission_id,
                Observation.status == "unresolved",
            )
        )
        if observation is None:
            raise StorageError(StorageCode.NOT_FOUND)
        evidence["evidence_type"] = "verified mistake with a separate tentative inference"
        evidence["tentative_inference"] = observation.note
    return evidence
