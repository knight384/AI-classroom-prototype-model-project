"""Typed classroom entry point for trusted internal callers."""

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime
from typing import Literal
from uuid import UUID

from classroom.adaptive.service import AdaptiveClassroom
from classroom.domain.assessment import QuizScore, StudentAnswer
from classroom.domain.lesson import ConceptIdentifier, DomainModel
from classroom.observability import measure
from classroom.storage.assessment import AssessmentRepository
from classroom.storage.catalog import CatalogRepository
from classroom.storage.contracts import (
    LessonHistoryEntry,
    MemoryClearResult,
    RetestOutcome,
    StorageCode,
    StorageError,
    StoredAssessment,
)
from classroom.storage.memory import MemoryRepository
from classroom.storage.service import PersistentClassroom, StudentMemoryService
from classroom.workflow.contracts import LearnerLesson, LessonStatus, WorkflowError


class ApplicationError(ValueError):
    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class AssessmentAvailability(DomainModel):
    state: Literal["unavailable", "ready", "accepted", "completed", "recovery_required"]
    correct_count: int | None = None
    total_count: int | None = None


class LearnerFeedback(DomainModel):
    question_id: UUID
    possible_misconception: str
    correction: str
    status: Literal["inferred"] = "inferred"


class LearnerResult(DomainModel):
    lesson_id: UUID
    score: QuizScore
    feedback_status: Literal["available", "unavailable", "not_needed", "cleared"]
    feedback: tuple[LearnerFeedback, ...]
    retest: RetestOutcome | None = None
    completed_at: datetime


class MemorySummary(DomainModel):
    concept_id: ConceptIdentifier
    tentative_note: str
    status: Literal["unresolved", "resolved"]
    observed_at: datetime


class ClassroomApplication:
    def __init__(
        self,
        catalog: CatalogRepository,
        adaptive: AdaptiveClassroom,
        assessments: AssessmentRepository,
        memory: MemoryRepository,
        clearing: StudentMemoryService,
        classroom: PersistentClassroom,
    ) -> None:
        self._catalog = catalog
        self._adaptive = adaptive
        self._assessments = assessments
        self._memory = memory
        self._clearing = clearing
        self._classroom = classroom
        self._closed = False

    def close(self) -> None:
        self._closed = True

    @contextmanager
    def _operation(self, name: str, owner: UUID) -> Iterator[None]:
        with measure("application", name):
            if self._closed:
                raise ApplicationError("worker_closed")
            if not isinstance(owner, UUID):
                raise ApplicationError("invalid_input")
            try:
                yield
            except (StorageError, WorkflowError) as exc:
                raise ApplicationError(exc.code.value) from None

    async def bootstrap_synthetic(self, owner: UUID) -> None:
        """Provision a UUID-only identity for the local development demonstration."""
        with self._operation("bootstrap_synthetic", owner):
            await self._adaptive.install_catalog()
            await self._catalog.create_learner(owner)

    async def start_lesson(
        self, owner: UUID, topic_id: str, *, lesson_id: UUID | None = None
    ) -> LearnerLesson:
        with self._operation("start_lesson", owner):
            return await self._adaptive.start_lesson(owner, topic_id, lesson_id=lesson_id)

    async def get_lesson(self, owner: UUID, lesson_id: UUID) -> LearnerLesson:
        with self._operation("get_lesson", owner):
            return await self._classroom.get_lesson(owner, lesson_id)

    async def get_status(self, owner: UUID, lesson_id: UUID) -> LessonStatus:
        return (await self.get_lesson(owner, lesson_id)).status

    async def assessment_availability(self, owner: UUID, lesson_id: UUID) -> AssessmentAvailability:
        with self._operation("assessment_availability", owner):
            lesson = await self._assessments.get_lesson(owner, lesson_id)
            if lesson.status == "invalidated":
                raise StorageError(StorageCode.STALE_EPOCH)
            if lesson.status == "created":
                return AssessmentAvailability(state="unavailable")
            if lesson.status == "completed":
                return AssessmentAvailability(state="completed")
            state: Literal["ready", "accepted", "recovery_required"] = (
                "ready" if lesson.status == "published" else "accepted"
            )
            try:
                await self._classroom.verify_published_checkpoint(owner, lesson_id)
            except StorageError as exc:
                if exc.code != StorageCode.RECOVERY_REQUIRED:
                    raise
                state = "recovery_required"
            if lesson.status == "published":
                return AssessmentAvailability(state=state)
            accepted = await self._classroom.get_assessment(owner, lesson_id)
            return AssessmentAvailability(
                state=state,
                correct_count=accepted.score.correct_count,
                total_count=accepted.score.total_count,
            )

    async def submit_answers(
        self, owner: UUID, lesson_id: UUID, answers: tuple[StudentAnswer, ...]
    ) -> LearnerResult:
        with self._operation("submit_answers", owner):
            if not 1 <= len(answers) <= 5:
                raise ApplicationError("invalid_input")
            return self._result(await self._classroom.submit_answers(owner, lesson_id, answers))

    async def get_result(self, owner: UUID, lesson_id: UUID) -> LearnerResult:
        with self._operation("get_result", owner):
            return self._result(await self._classroom.get_assessment(owner, lesson_id))

    @staticmethod
    def _result(stored: StoredAssessment) -> LearnerResult:
        if stored.completed_at is None or stored.feedback_status == "pending":
            raise ApplicationError("not_ready")
        return LearnerResult(
            lesson_id=stored.lesson_id,
            score=stored.score,
            feedback_status=stored.feedback_status,
            feedback=tuple(
                LearnerFeedback(
                    question_id=item.evidence.question_id,
                    possible_misconception=item.possible_misconception,
                    correction=item.correction,
                )
                for item in stored.observations
            ),
            retest=stored.retest,
            completed_at=stored.completed_at,
        )

    async def history(self, owner: UUID, *, limit: int = 20) -> tuple[LessonHistoryEntry, ...]:
        with self._operation("history", owner):
            return await self._assessments.history(owner, limit=limit)

    async def memory(self, owner: UUID, *, limit: int = 20) -> tuple[MemorySummary, ...]:
        with self._operation("memory", owner):
            items = await self._memory.list_observations(owner, limit=limit)
            return tuple(
                MemorySummary(
                    concept_id=item.concept_id,
                    tentative_note=item.note,
                    status=item.status,
                    observed_at=item.created_at,
                )
                for item in items
            )

    async def clear_memory(self, owner: UUID) -> MemoryClearResult:
        with self._operation("clear_memory", owner):
            return await self._clearing.clear_memory(owner)

    async def retry_checkpoint_cleanup(self, owner: UUID) -> bool:
        with self._operation("checkpoint_cleanup", owner):
            return await self._clearing.retry_checkpoint_cleanup(owner)

    async def reconcile(self, owner: UUID, lesson_id: UUID) -> LearnerLesson:
        with self._operation("checkpoint_reconcile", owner):
            lesson = await self._assessments.get_lesson(owner, lesson_id)
            if lesson.status == "invalidated":
                raise StorageError(StorageCode.STALE_EPOCH)
            if lesson.status == "created":
                resumed = await self._classroom.recover_preparation(
                    owner, lesson_id, lesson.topic_id
                )
                if resumed is None:
                    raise StorageError(StorageCode.RECOVERY_REQUIRED)
                return resumed
            if lesson.status == "published":
                await self._classroom.verify_published_checkpoint(owner, lesson_id)
            if lesson.status == "submitted":
                await self._classroom.resume_accepted(owner, lesson_id)
            return await self._classroom.get_lesson(owner, lesson_id)
