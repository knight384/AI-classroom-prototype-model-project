from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from classroom.domain.lesson import DomainModel


class JobKind(StrEnum):
    PREPARE = "prepare"
    RESUME = "resume"
    CLEANUP = "cleanup"
    DOCUMENT = "document"
    TUTOR = "tutor"
    NOTE = "note"
    VISUAL = "visual"
    FLASHCARD = "flashcard"


class JobState(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    RECOVERY_REQUIRED = "recovery_required"


class CommandReceipt(DomainModel):
    job_id: UUID
    lesson_id: UUID | None
    submission_id: UUID | None = None


class JobStatus(DomainModel):
    job_id: UUID
    lesson_id: UUID | None
    kind: JobKind
    state: JobState
    attempts: int
    scheduled_at: datetime
    failure: str | None


@dataclass(frozen=True, slots=True)
class Lease:
    job_id: UUID
    owner_id: UUID
    lesson_id: UUID | None
    kind: JobKind
    worker_id: str
    generation: int
    attempt: int
    max_attempts: int
    created_at: datetime


class JobError(ValueError):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)
