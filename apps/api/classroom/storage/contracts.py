from datetime import datetime
from enum import StrEnum
from typing import Literal
from uuid import UUID

from classroom.domain.assessment import MisconceptionObservation, QuizScore, StudentAnswer
from classroom.domain.lesson import ConceptIdentifier, DomainModel
from classroom.workflow.contracts import LessonFailure


class StorageCode(StrEnum):
    NOT_FOUND = "not_found"
    CONFLICT = "conflict"
    INVALID_INPUT = "invalid_input"
    NOT_READY = "not_ready"
    STALE_EPOCH = "stale_epoch"
    UNAVAILABLE = "storage_unavailable"
    INCONSISTENT = "inconsistent_storage"
    RECOVERY_REQUIRED = "recovery_required"


class StorageError(ValueError):
    def __init__(self, code: StorageCode):
        self.code = code
        super().__init__(code.value)


class LessonRecord(DomainModel):
    id: UUID
    owner_id: UUID
    topic_id: ConceptIdentifier
    memory_epoch: int
    status: Literal["created", "published", "submitted", "completed", "invalidated"]
    checkpoint_cleanup_pending: bool
    checkpoint_purged_at: datetime | None


class LessonHistoryEntry(DomainModel):
    lesson_id: UUID
    topic_id: ConceptIdentifier
    status: Literal["created", "published", "submitted", "completed", "invalidated"]
    created_at: datetime


class AcceptedSubmission(DomainModel):
    id: UUID
    lesson_id: UUID
    answers: tuple[StudentAnswer, ...]


class RetestOutcome(DomainModel):
    includes_targeted_retest: bool
    observation_resolved: bool
    revision_may_help: bool


class StoredAssessment(DomainModel):
    lesson_id: UUID
    submission_id: UUID
    score: QuizScore
    feedback_status: Literal["pending", "available", "unavailable", "not_needed", "cleared"]
    observations: tuple[MisconceptionObservation, ...]
    feedback_failure: LessonFailure | None = None
    completed_at: datetime | None
    retest: RetestOutcome | None = None


class MemoryObservation(DomainModel):
    id: UUID
    owner_id: UUID
    lesson_id: UUID
    submission_id: UUID
    question_id: UUID
    concept_id: ConceptIdentifier
    note: str
    status: Literal["unresolved", "resolved"]
    memory_epoch: int
    model_id: str | None
    prompt_version: str | None
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None


class MemoryClearResult(DomainModel):
    memory_epoch: int
    checkpoint_cleanup_pending: bool
