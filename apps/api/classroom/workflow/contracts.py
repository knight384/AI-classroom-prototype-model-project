from enum import StrEnum
from typing import TypedDict
from uuid import UUID

from pydantic import JsonValue, TypeAdapter

from classroom.domain.assessment import (
    LearnerQuiz,
    MisconceptionObservation,
    QuizScore,
    StudentAnswer,
)
from classroom.domain.lesson import (
    ClassmateDoubt,
    DomainModel,
    LessonExplanation,
    TeacherDoubtResponse,
)

SCHEMA_VERSION = 1
type JsonObject = dict[str, JsonValue]
SUBMISSION = TypeAdapter(tuple[StudentAnswer, ...])
DOUBTS = TypeAdapter(tuple[ClassmateDoubt, ...])
DOUBT_ANSWERS = TypeAdapter(tuple[TeacherDoubtResponse, ...])
OBSERVATIONS = TypeAdapter(tuple[MisconceptionObservation, ...])


class LessonStatus(StrEnum):
    CREATED = "created"
    GENERATING_LESSON = "generating_lesson"
    GENERATING_ASSESSMENT = "generating_assessment"
    AWAITING_ANSWERS = "awaiting_answers"
    PROCESSING_SUBMISSION = "processing_submission"
    GRADING = "grading"
    COMPLETED = "completed"
    FAILED = "failed"


class WorkflowErrorCode(StrEnum):
    NOT_FOUND = "not_found"
    NOT_READY = "not_ready"
    INVALID_SUBMISSION = "invalid_submission"
    CONFLICT = "conflict"
    CHECKPOINT_FAILURE = "checkpoint_failure"
    INVALID_CHECKPOINT = "invalid_checkpoint"
    WORKFLOW_FAILURE = "workflow_failure"


class WorkflowError(ValueError):
    def __init__(self, code: WorkflowErrorCode):
        self.code = code
        super().__init__(code.value)


class LessonFailure(DomainModel):
    stage: str
    category: str


class LessonAdaptation(DomainModel):
    personalized: bool
    prior_observations_available: bool
    includes_targeted_retest: bool


class LearnerLesson(DomainModel):
    lesson_id: UUID
    status: LessonStatus
    explanation: LessonExplanation | None = None
    quiz: LearnerQuiz | None = None
    doubts: tuple[ClassmateDoubt, ...] = ()
    doubt_responses: tuple[TeacherDoubtResponse, ...] = ()
    failure: LessonFailure | None = None
    adaptation: LessonAdaptation | None = None


class CompletedAssessment(DomainModel):
    lesson_id: UUID
    score: QuizScore
    observations: tuple[MisconceptionObservation, ...]
    feedback_failure: LessonFailure | None = None


class ClassroomState(TypedDict, total=False):
    lesson_id: str
    schema_version: int
    status: str
    context: JsonObject
    explanation: JsonObject
    teach_metadata: JsonObject
    quiz: JsonObject
    quiz_metadata: JsonObject
    quiz_failure: JsonObject
    doubts: list[JsonObject]
    classmate_metadata: JsonObject
    classmate_failure: JsonObject
    doubt_responses: list[JsonObject]
    doubt_metadata: JsonObject
    submission: list[JsonObject]
    score: JsonObject
    observations: list[JsonObject]
    tracker_metadata: JsonObject
    failure: JsonObject
    feedback_failure: JsonObject


def dump(value: DomainModel) -> JsonObject:
    return value.model_dump(mode="json", exclude_computed_fields=True)
