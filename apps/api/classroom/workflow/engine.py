import asyncio
import sqlite3
from typing import cast
from uuid import NAMESPACE_URL, UUID, uuid4, uuid5

import psycopg
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command, StateSnapshot
from pydantic import ValidationError

from classroom.agents.classmate import ClassmateAgent
from classroom.agents.contracts import AgentExecutionMetadata
from classroom.agents.quiz_master import QuizMasterAgent
from classroom.agents.teacher import TeacherAgent
from classroom.agents.tracker import TrackerAgent
from classroom.domain.assessment import (
    InternalQuiz,
    QuizScore,
    StudentAnswer,
    SubmissionError,
    validate_submission,
)
from classroom.domain.lesson import StudentLearningContext
from classroom.providers.contracts import ProviderError
from classroom.workflow.contracts import (
    OBSERVATIONS,
    SCHEMA_VERSION,
    SUBMISSION,
    ClassroomState,
    CompletedAssessment,
    LearnerLesson,
    LessonStatus,
    WorkflowError,
    WorkflowErrorCode,
    dump,
)
from classroom.workflow.graph import build_graph, learner_view


def _thread_config(lesson_id: UUID) -> RunnableConfig:
    thread_id = uuid5(NAMESPACE_URL, f"adaptive-ai-classroom/workflow/{lesson_id}")
    return {"configurable": {"thread_id": str(thread_id)}}


class ClassroomEngine:
    """Own graph execution in a single worker. Get agent and saver lifetimes from the caller."""

    def __init__(
        self,
        *,
        teacher: TeacherAgent,
        quiz_master: QuizMasterAgent,
        classmate: ClassmateAgent,
        tracker: TrackerAgent,
        saver: BaseCheckpointSaver,
    ) -> None:
        self._graph: CompiledStateGraph = build_graph(
            teacher, quiz_master, classmate, tracker, saver
        )
        self._saver = saver
        self._locks = tuple(asyncio.Lock() for _ in range(64))

    def _lock(self, lesson_id: UUID) -> asyncio.Lock:
        return self._locks[lesson_id.int % len(self._locks)]

    async def _snapshot(
        self, lesson_id: UUID, *, allow_missing: bool = False
    ) -> tuple[StateSnapshot, ClassroomState]:
        try:
            snapshot = await self._graph.aget_state(_thread_config(lesson_id))
        except Exception:
            raise WorkflowError(WorkflowErrorCode.CHECKPOINT_FAILURE) from None
        state = cast(ClassroomState, snapshot.values)
        if not state and not allow_missing:
            raise WorkflowError(WorkflowErrorCode.NOT_FOUND)
        if state:
            try:
                if state["schema_version"] != SCHEMA_VERSION or state["lesson_id"] != str(
                    lesson_id
                ):
                    raise ValueError
                LessonStatus(state["status"])
            except (KeyError, ValueError):
                raise WorkflowError(WorkflowErrorCode.INVALID_CHECKPOINT) from None
        return snapshot, state

    async def _run(
        self, lesson_id: UUID, payload: ClassroomState | Command | None
    ) -> LearnerLesson:
        try:
            await self._graph.ainvoke(payload, _thread_config(lesson_id), durability="sync")
        except (sqlite3.Error, psycopg.Error, OSError):
            raise WorkflowError(WorkflowErrorCode.CHECKPOINT_FAILURE) from None
        except ProviderError:
            raise
        except Exception:
            raise WorkflowError(WorkflowErrorCode.WORKFLOW_FAILURE) from None
        return await self.get_lesson(lesson_id)

    async def start_lesson(
        self, context: StudentLearningContext, *, lesson_id: UUID | None = None
    ) -> LearnerLesson:
        lesson_id = lesson_id or uuid4()
        filtered = context.relevant_only()
        async with self._lock(lesson_id):
            snapshot, state = await self._snapshot(lesson_id, allow_missing=True)
            if not state:
                return await self._run(
                    lesson_id,
                    {
                        "lesson_id": str(lesson_id),
                        "schema_version": SCHEMA_VERSION,
                        "status": LessonStatus.CREATED.value,
                        "context": dump(filtered),
                    },
                )
            if state.get("context") != dump(filtered):
                raise WorkflowError(WorkflowErrorCode.CONFLICT)
            if snapshot.next and not snapshot.interrupts and "submission" not in state:
                return await self._run(lesson_id, None)
            return self._project(state)

    @staticmethod
    def _visible_status(snapshot: StateSnapshot, state: ClassroomState) -> LessonStatus:
        status = LessonStatus(state["status"])
        if status == LessonStatus.AWAITING_ANSWERS and not snapshot.interrupts:
            return LessonStatus.GENERATING_ASSESSMENT
        return status

    async def get_status(self, lesson_id: UUID) -> LessonStatus:
        snapshot, state = await self._snapshot(lesson_id)
        return self._visible_status(snapshot, state)

    async def get_lesson(self, lesson_id: UUID) -> LearnerLesson:
        snapshot, state = await self._snapshot(lesson_id)
        return self._project({**state, "status": self._visible_status(snapshot, state).value})

    @staticmethod
    def _project(state: ClassroomState) -> LearnerLesson:
        try:
            return learner_view(state)
        except (KeyError, ValidationError, ValueError):
            raise WorkflowError(WorkflowErrorCode.INVALID_CHECKPOINT) from None

    async def submit_answers(
        self, lesson_id: UUID, answers: tuple[StudentAnswer, ...]
    ) -> LearnerLesson:
        async with self._lock(lesson_id):
            snapshot, state = await self._snapshot(lesson_id)
            if "submission" not in state and (
                state["status"] != LessonStatus.AWAITING_ANSWERS or not snapshot.interrupts
            ):
                raise WorkflowError(WorkflowErrorCode.NOT_READY)
            try:
                quiz = InternalQuiz.model_validate(state["quiz"])
            except (KeyError, ValidationError):
                raise WorkflowError(WorkflowErrorCode.INVALID_CHECKPOINT) from None
            try:
                accepted = validate_submission(quiz, SUBMISSION.validate_python(answers))
            except (ValidationError, SubmissionError):
                raise WorkflowError(WorkflowErrorCode.INVALID_SUBMISSION) from None
            payload = [dump(answer) for answer in accepted]
            if "submission" in state:
                if state["submission"] != payload:
                    raise WorkflowError(WorkflowErrorCode.CONFLICT)
                if snapshot.next:
                    return await self._run(lesson_id, None)
                return self._project(state)
            return await self._run(lesson_id, Command(resume=payload))

    async def get_assessment(self, lesson_id: UUID) -> CompletedAssessment:
        _, state = await self._snapshot(lesson_id)
        if state["status"] != LessonStatus.COMPLETED:
            raise WorkflowError(WorkflowErrorCode.NOT_READY)
        try:
            return CompletedAssessment(
                lesson_id=lesson_id,
                score=QuizScore.model_validate(state["score"]),
                observations=OBSERVATIONS.validate_python(state["observations"]),
                feedback_failure=state.get("feedback_failure"),
            )
        except (KeyError, ValidationError):
            raise WorkflowError(WorkflowErrorCode.INVALID_CHECKPOINT) from None

    async def get_learning_context(self, lesson_id: UUID) -> StudentLearningContext:
        """Internal recovery access. Never return this context to a learner."""
        _, state = await self._snapshot(lesson_id)
        try:
            return StudentLearningContext.model_validate(state["context"])
        except (KeyError, ValidationError):
            raise WorkflowError(WorkflowErrorCode.INVALID_CHECKPOINT) from None

    async def get_private_quiz(self, lesson_id: UUID) -> InternalQuiz:
        """Internal persistence access. Never return this DTO to a learner."""
        snapshot, state = await self._snapshot(lesson_id)
        if self._visible_status(snapshot, state) not in {
            LessonStatus.AWAITING_ANSWERS,
            LessonStatus.PROCESSING_SUBMISSION,
            LessonStatus.GRADING,
            LessonStatus.COMPLETED,
        }:
            raise WorkflowError(WorkflowErrorCode.NOT_READY)
        try:
            return InternalQuiz.model_validate(state["quiz"])
        except (KeyError, ValidationError):
            raise WorkflowError(WorkflowErrorCode.INVALID_CHECKPOINT) from None

    async def get_feedback_metadata(self, lesson_id: UUID) -> AgentExecutionMetadata | None:
        _, state = await self._snapshot(lesson_id)
        if state["status"] != LessonStatus.COMPLETED:
            raise WorkflowError(WorkflowErrorCode.NOT_READY)
        value = state.get("tracker_metadata")
        try:
            return AgentExecutionMetadata.model_validate(value) if value else None
        except ValidationError:
            raise WorkflowError(WorkflowErrorCode.INVALID_CHECKPOINT) from None

    async def delete_checkpoint(self, lesson_id: UUID) -> None:
        """Caller must validate ownership and invalidate the lesson before deletion."""
        async with self._lock(lesson_id):
            try:
                await self._saver.adelete_thread(
                    _thread_config(lesson_id)["configurable"]["thread_id"]
                )
            except Exception:
                raise WorkflowError(WorkflowErrorCode.CHECKPOINT_FAILURE) from None
