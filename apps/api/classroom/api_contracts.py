from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import Field, model_validator

from classroom.domain.assessment import OptionId
from classroom.domain.lesson import ConceptIdentifier, DomainModel

type LessonState = Literal[
    "queued", "generating", "awaiting_answers", "scoring", "completed", "failed", "expired"
]


class TopicView(DomainModel):
    id: ConceptIdentifier
    label: str
    description: str
    curriculum_version: str
    focus_concepts: tuple[str, ...]


class CreateLesson(DomainModel):
    topic_id: ConceptIdentifier


class Choice(DomainModel):
    question_id: UUID
    choice: OptionId


class SubmissionBody(DomainModel):
    gate_token: str = Field(min_length=1, max_length=128, repr=False)
    answers: tuple[Choice, ...] = Field(min_length=3, max_length=3)

    @model_validator(mode="after")
    def distinct_questions(self):
        if len({answer.question_id for answer in self.answers}) != 3:
            raise ValueError("Each question must be answered once")
        return self


class LessonAck(DomainModel):
    lesson_id: UUID
    status: Literal["queued", "scoring"]
    poll_after_seconds: int = 2


class SubmissionAck(DomainModel):
    lesson_id: UUID
    submission_id: UUID
    status: Literal["scoring"] = "scoring"
    poll_after_seconds: int = 2


class ClearAck(DomainModel):
    operation_id: UUID
    status: Literal["pending"] = "pending"
    poll_after_seconds: int = 2


class CleanupView(DomainModel):
    operation_id: UUID
    status: Literal["pending", "complete", "needs_retry"]


class LessonSummary(DomainModel):
    lesson_id: UUID
    topic_id: ConceptIdentifier
    created_at: datetime
    status: LessonState


class OptionView(DomainModel):
    choice: OptionId
    label: str


class QuestionView(DomainModel):
    question_id: UUID
    prompt: str
    options: tuple[OptionView, ...]


class DoubtView(DomainModel):
    question: str
    reply: str | None


class LessonContent(DomainModel):
    explanation: str
    doubts: tuple[DoubtView, ...]
    questions: tuple[QuestionView, ...]
    personalized: bool
    includes_targeted_retest: bool


class QuestionResult(DomainModel):
    question_id: UUID
    selected_choice: OptionId
    correct_choice: OptionId
    is_correct: bool
    possible_misconception: str | None = None
    correction: str | None = None


class ScoreView(DomainModel):
    correct_count: int
    total_count: int
    feedback_status: Literal["pending", "available", "unavailable", "not_needed", "cleared"]
    questions: tuple[QuestionResult, ...] | None = None
    observation_resolved: bool | None = None


class LessonDetail(LessonSummary):
    content: LessonContent | None = None
    gate_token: str | None = None
    gate_expires_at: datetime | None = None
    submission_id: UUID | None = None
    score: ScoreView | None = None
    stage: str | None = None
    reason: str | None = None
    retry_allowed: bool | None = None
    poll_after_seconds: int | None = None
    action: Literal["start_new_lesson"] | None = None


class MemoryItem(DomainModel):
    concept_id: ConceptIdentifier
    tentative_note: str
    status: Literal["unresolved", "resolved"]
    observed_at: datetime
    resolved_at: datetime | None


class Page[T](DomainModel):
    items: tuple[T, ...]
    next_cursor: str | None
