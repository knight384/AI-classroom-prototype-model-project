from typing import Literal

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import interrupt
from pydantic import ValidationError

from classroom.agents.classmate import ClassmateAgent
from classroom.agents.contracts import AgentOutputError
from classroom.agents.quiz_master import QuizMasterAgent
from classroom.agents.teacher import TeacherAgent
from classroom.agents.tracker import TrackerAgent
from classroom.domain.assessment import (
    InternalQuiz,
    QuizScore,
    SubmissionError,
    validate_submission,
)
from classroom.domain.lesson import LessonExplanation, StudentLearningContext
from classroom.observability import measure
from classroom.providers.contracts import Outcome, ProviderError
from classroom.storage.fencing import active_lease
from classroom.workflow.contracts import (
    DOUBT_ANSWERS,
    DOUBTS,
    SUBMISSION,
    ClassroomState,
    JsonObject,
    LearnerLesson,
    LessonAdaptation,
    LessonFailure,
    LessonStatus,
    dump,
)


def _failure(stage: str, error: ProviderError | AgentOutputError) -> JsonObject:
    category = error.outcome.value if isinstance(error, ProviderError) else "invalid_agent_output"
    return dump(LessonFailure(stage=stage, category=category))


def learner_view(state: ClassroomState) -> LearnerLesson:
    status = LessonStatus(state["status"])
    failure = state.get("failure") or state.get("feedback_failure")
    if status not in {
        LessonStatus.AWAITING_ANSWERS,
        LessonStatus.PROCESSING_SUBMISSION,
        LessonStatus.GRADING,
        LessonStatus.COMPLETED,
    }:
        return LearnerLesson(lesson_id=state["lesson_id"], status=status, failure=failure)
    recall = StudentLearningContext.model_validate(state["context"]).adaptive_recall
    adaptation = None
    if recall is not None:
        adaptation = LessonAdaptation(
            personalized=bool(recall.observation_ids),
            prior_observations_available=bool(recall.observation_ids),
            includes_targeted_retest=recall.primary_target is not None,
        )
    return LearnerLesson(
        lesson_id=state["lesson_id"],
        status=status,
        explanation=LessonExplanation.model_validate(state["explanation"]),
        quiz=InternalQuiz.model_validate(state["quiz"]).for_learner(),
        doubts=DOUBTS.validate_python(state["doubts"]),
        doubt_responses=DOUBT_ANSWERS.validate_python(state["doubt_responses"]),
        failure=failure,
        adaptation=adaptation,
    )


def _retry_queued_preparation(error: Exception) -> None:
    if (
        active_lease.get() is not None
        and isinstance(error, ProviderError)
        and error.outcome
        in {
            Outcome.TIMEOUT,
            Outcome.NETWORK,
            Outcome.UNAVAILABLE,
            Outcome.RATE_LIMIT,
        }
    ):
        raise error


def build_graph(
    teacher: TeacherAgent,
    quiz_master: QuizMasterAgent,
    classmate: ClassmateAgent,
    tracker: TrackerAgent,
    saver: BaseCheckpointSaver,
) -> CompiledStateGraph:
    def load_context(state: ClassroomState) -> ClassroomState:
        context = StudentLearningContext.model_validate(state["context"])
        filtered = context.relevant_only()
        return {"context": dump(filtered), "status": LessonStatus.GENERATING_LESSON.value}

    async def teach(state: ClassroomState) -> ClassroomState:
        try:
            with measure("agent", "teach"):
                reply = await teacher.explain(
                    StudentLearningContext.model_validate(state["context"])
                )
        except (ProviderError, AgentOutputError) as exc:
            _retry_queued_preparation(exc)
            return {"failure": _failure("teach", exc), "status": LessonStatus.FAILED.value}
        return {
            "explanation": dump(reply.value),
            "teach_metadata": dump(reply.metadata),
            "status": LessonStatus.GENERATING_ASSESSMENT.value,
        }

    async def quiz(state: ClassroomState) -> ClassroomState:
        try:
            with measure("agent", "quiz"):
                reply = await quiz_master.generate(
                    StudentLearningContext.model_validate(state["context"]),
                    LessonExplanation.model_validate(state["explanation"]),
                )
        except (ProviderError, AgentOutputError) as exc:
            _retry_queued_preparation(exc)
            return {"quiz_failure": _failure("quiz", exc)}
        return {"quiz": dump(reply.value), "quiz_metadata": dump(reply.metadata)}

    async def ask_doubts(state: ClassroomState) -> ClassroomState:
        try:
            with measure("agent", "classmate"):
                reply = await classmate.generate(
                    StudentLearningContext.model_validate(state["context"]).topic,
                    LessonExplanation.model_validate(state["explanation"]),
                )
        except (ProviderError, AgentOutputError) as exc:
            _retry_queued_preparation(exc)
            return {"classmate_failure": _failure("classmate", exc)}
        return {
            "doubts": [dump(item) for item in reply.value],
            "classmate_metadata": dump(reply.metadata),
        }

    async def answer_doubts(state: ClassroomState) -> ClassroomState:
        failure = state.get("quiz_failure") or state.get("classmate_failure")
        if failure:
            return {"failure": failure, "status": LessonStatus.FAILED.value}
        try:
            with measure("agent", "answer_doubts"):
                reply = await teacher.answer_doubts(
                    StudentLearningContext.model_validate(state["context"]).topic,
                    LessonExplanation.model_validate(state["explanation"]),
                    DOUBTS.validate_python(state["doubts"]),
                )
        except (ProviderError, AgentOutputError) as exc:
            _retry_queued_preparation(exc)
            return {"failure": _failure("answer_doubts", exc), "status": LessonStatus.FAILED.value}
        return {
            "doubt_responses": [dump(item) for item in reply.value],
            "doubt_metadata": dump(reply.metadata),
        }

    def ready(state: ClassroomState) -> ClassroomState:
        assessment = InternalQuiz.model_validate(state["quiz"])
        doubts = DOUBTS.validate_python(state["doubts"])
        responses = DOUBT_ANSWERS.validate_python(state["doubt_responses"])
        topic = StudentLearningContext.model_validate(state["context"]).topic
        if (
            assessment.topic_id != topic.id
            or len(assessment.questions) != 3
            or len(doubts) != 2
            or tuple(item.id for item in doubts) != tuple(item.doubt_id for item in responses)
        ):
            failure = LessonFailure(stage="ready", category="invalid_assessment")
            return {"failure": dump(failure), "status": LessonStatus.FAILED.value}
        return {"status": LessonStatus.AWAITING_ANSWERS.value}

    def collect(state: ClassroomState) -> ClassroomState:
        assessment = InternalQuiz.model_validate(state["quiz"])
        payload = dump(learner_view(state))
        while True:
            candidate = interrupt(payload)
            try:
                submission = validate_submission(assessment, SUBMISSION.validate_python(candidate))
            except (ValidationError, SubmissionError):
                payload = {**payload, "submission_error": "invalid_submission"}
            else:
                return {
                    "submission": [dump(answer) for answer in submission],
                    "status": LessonStatus.PROCESSING_SUBMISSION.value,
                }

    def grade(state: ClassroomState) -> ClassroomState:
        score = tracker.grade(
            InternalQuiz.model_validate(state["quiz"]),
            SUBMISSION.validate_python(state["submission"]),
        )
        return {"score": dump(score), "status": LessonStatus.GRADING.value}

    async def analyze(state: ClassroomState) -> ClassroomState:
        score = QuizScore.model_validate(state["score"])
        if score.correct_count == score.total_count:
            return {"observations": []}
        try:
            with measure("agent", "tracker"):
                reply = await tracker.analyze(score)
        except (ProviderError, AgentOutputError) as exc:
            return {"observations": [], "feedback_failure": _failure("tracker", exc)}
        update: ClassroomState = {"observations": [dump(item) for item in reply.observations]}
        if reply.metadata is not None:
            update["tracker_metadata"] = dump(reply.metadata)
        return update

    def finalize(_: ClassroomState) -> ClassroomState:
        return {"status": LessonStatus.COMPLETED.value}

    def route(state: ClassroomState) -> Literal["halt", "continue"]:
        return "halt" if state["status"] == LessonStatus.FAILED.value else "continue"

    def fan_out(state: ClassroomState) -> list[str]:
        return [END] if route(state) == "halt" else ["quiz", "classmate"]

    builder = StateGraph(ClassroomState)
    builder.add_node("load_context", load_context)
    builder.add_node("teach", teach)
    builder.add_node("quiz", quiz)
    builder.add_node("classmate", ask_doubts)
    builder.add_node("answer_doubts", answer_doubts)
    builder.add_node("ready", ready)
    builder.add_node("collect", collect)
    builder.add_node("grade", grade)
    builder.add_node("analyze", analyze)
    builder.add_node("finalize", finalize)
    builder.add_edge(START, "load_context")
    builder.add_edge("load_context", "teach")
    builder.add_conditional_edges("teach", fan_out, ["quiz", "classmate", END])
    builder.add_edge(["quiz", "classmate"], "answer_doubts")
    builder.add_conditional_edges("answer_doubts", route, {"halt": END, "continue": "ready"})
    builder.add_conditional_edges("ready", route, {"halt": END, "continue": "collect"})
    builder.add_edge("collect", "grade")
    builder.add_edge("grade", "analyze")
    builder.add_edge("analyze", "finalize")
    builder.add_edge("finalize", END)
    return builder.compile(checkpointer=saver)
