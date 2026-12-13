import asyncio
import json
import os
import subprocess
import sys
from uuid import uuid4

import pytest
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from workflow_support import WorkflowProvider, answers_for, create_engine

from classroom.agents.tracker import TrackerAgent
from classroom.domain.assessment import StudentAnswer
from classroom.domain.lesson import StudentLearningContext
from classroom.providers.contracts import Outcome, ProviderError
from classroom.workflow.checkpoints import open_sqlite_checkpoints
from classroom.workflow.contracts import (
    SCHEMA_VERSION,
    LessonStatus,
    WorkflowError,
    WorkflowErrorCode,
    dump,
)
from classroom.workflow.engine import _thread_config


@pytest.fixture
def learning_context(classroom_topic):
    return StudentLearningContext(
        topic=classroom_topic,
        previous_misconceptions=[
            {"concept_id": "current", "note": "Reciprocal relationship confusion."},
            {"concept_id": "plants", "note": "Irrelevant observation."},
        ],
    )


class CountingTracker(TrackerAgent):
    def __init__(self, provider):
        super().__init__(provider)
        self.grade_calls = 0

    def grade(self, quiz, answers):
        self.grade_calls += 1
        return super().grade(quiz, answers)


def assert_learner_safe(payload):
    quiz = payload["quiz"]
    for item in quiz["questions"]:
        assert set(item) == {"id", "stem", "concept_id", "options"}
        assert len(item["options"]) == 4
    assert "thread_id" not in json.dumps(payload)
    assert "answer_key" not in json.dumps(payload)
    assert "Reciprocal relationship confusion" not in json.dumps(payload)


def test_parallel_overlap_single_join_safe_interrupt(learning_context, quiz_payload):
    async def run():
        both_started = asyncio.Event()
        release = asyncio.Event()
        started: set[str] = set()

        class BarrierProvider(WorkflowProvider):
            async def generate_structured(self, request, response_model):
                if response_model.__name__ in {"QuizDraft", "DoubtDraft"}:
                    started.add(response_model.__name__)
                    if len(started) == 2:
                        both_started.set()
                    await release.wait()
                return await super().generate_structured(request, response_model)

        provider = BarrierProvider(quiz_payload)
        engine = create_engine(provider, InMemorySaver())
        lesson_id = uuid4()
        task = asyncio.create_task(engine.start_lesson(learning_context, lesson_id=lesson_id))
        try:
            await asyncio.wait_for(both_started.wait(), 3)
            assert await engine.get_status(lesson_id) == LessonStatus.GENERATING_ASSESSMENT
            assert provider.calls == ["teach"]
        finally:
            release.set()
        lesson = await task
        assert lesson.status == LessonStatus.AWAITING_ANSWERS
        assert provider.calls.count("DoubtAnswers") == 1
        assert (
            provider.requests["QuizDraft"]["explanation"]
            == (provider.requests["DoubtDraft"]["explanation"])
        )
        assert "Irrelevant" not in json.dumps(provider.requests)
        assert len(lesson.doubt_responses) == len(lesson.doubts) == 2
        assert_learner_safe(lesson.model_dump(mode="json"))
        snapshot = await engine._graph.aget_state(_thread_config(lesson_id))
        assert len(snapshot.interrupts) == 1
        assert_learner_safe(snapshot.interrupts[0].value)
        assert snapshot.next == ("collect",)
        json.dumps(snapshot.values)
        assert "answer_key" in json.dumps(snapshot.values)

    asyncio.run(run())


@pytest.mark.parametrize("problem", ["missing", "duplicate", "mismatch", "invalid_option"])
def test_engine_rejects_invalid_submission_without_consuming_pause(
    learning_context, quiz_payload, problem
):
    async def run():
        provider = WorkflowProvider(quiz_payload)
        tracker = CountingTracker(provider)
        engine = create_engine(provider, InMemorySaver(), tracker)
        lesson = await engine.start_lesson(learning_context)
        answers = answers_for(lesson)
        invalid = {
            "missing": answers[:-1],
            "duplicate": answers + answers[:1],
            "mismatch": answers + (StudentAnswer(question_id=uuid4(), selected_option_id="A"),),
            "invalid_option": (
                {"question_id": str(answers[0].question_id), "selected_option_id": "Z"},
                *answers[1:],
            ),
        }
        with pytest.raises(WorkflowError) as error:
            await engine.submit_answers(lesson.lesson_id, invalid[problem])
        assert error.value.code == WorkflowErrorCode.INVALID_SUBMISSION
        assert await engine.get_lesson(lesson.lesson_id) == lesson
        assert tracker.grade_calls == 0
        await engine.submit_answers(lesson.lesson_id, answers)
        assert (await engine.get_assessment(lesson.lesson_id)).score.correct_count == 3

    asyncio.run(run())


def test_quiz_is_hidden_until_the_dynamic_interrupt_is_durable(learning_context, quiz_payload):
    async def run():
        provider = WorkflowProvider(quiz_payload)
        engine = create_engine(provider, InMemorySaver())
        lesson_id = uuid4()
        await engine._graph.ainvoke(
            {
                "lesson_id": str(lesson_id),
                "schema_version": SCHEMA_VERSION,
                "status": LessonStatus.CREATED.value,
                "context": dump(learning_context),
            },
            _thread_config(lesson_id),
            interrupt_before=["collect"],
            durability="sync",
        )
        assert await engine.get_status(lesson_id) == LessonStatus.GENERATING_ASSESSMENT
        assert (await engine.get_lesson(lesson_id)).quiz is None
        assert (await engine.start_lesson(learning_context, lesson_id=lesson_id)).quiz is not None
        assert provider.calls.count("QuizDraft") == 1

    asyncio.run(run())


def test_checkpoint_rejects_direct_bad_resume_and_keeps_pause(learning_context, quiz_payload):
    async def run():
        engine = create_engine(WorkflowProvider(quiz_payload), InMemorySaver())
        lesson = await engine.start_lesson(learning_context)
        config = _thread_config(lesson.lesson_id)
        await engine._graph.ainvoke(Command(resume=[]), config, durability="sync")
        snapshot = await engine._graph.aget_state(config)
        assert snapshot.interrupts[0].value["submission_error"] == "invalid_submission"
        assert_learner_safe(snapshot.interrupts[0].value)
        await engine.submit_answers(lesson.lesson_id, answers_for(lesson))
        assert await engine.get_status(lesson.lesson_id) == LessonStatus.COMPLETED

    asyncio.run(run())


def test_replay_duplicate_conflict_and_no_model_for_all_correct(learning_context, quiz_payload):
    async def run():
        provider = WorkflowProvider(quiz_payload)
        tracker = CountingTracker(provider)
        engine = create_engine(provider, InMemorySaver(), tracker)
        lesson_id = uuid4()
        lesson = await engine.start_lesson(learning_context, lesson_id=lesson_id)
        assert await engine.start_lesson(learning_context, lesson_id=lesson_id) == lesson
        changed = learning_context.model_copy(update={"previous_misconceptions": ()})
        with pytest.raises(WorkflowError) as error:
            await engine.start_lesson(changed, lesson_id=lesson_id)
        assert error.value.code == WorkflowErrorCode.CONFLICT
        with pytest.raises(WorkflowError) as error:
            await engine.get_assessment(lesson_id)
        assert error.value.code == WorkflowErrorCode.NOT_READY
        answers = answers_for(lesson)
        first, replay = await asyncio.gather(
            engine.submit_answers(lesson_id, answers),
            engine.submit_answers(lesson_id, answers[::-1]),
        )
        assert first == replay
        assert tracker.grade_calls == 1
        assert provider.calls.count("teach") == 1
        assert "ObservationBatch" not in provider.calls
        with pytest.raises(WorkflowError) as error:
            await engine.submit_answers(lesson_id, answers_for(lesson, "DBC"))
        assert error.value.code == WorkflowErrorCode.CONFLICT
        result = await engine.get_assessment(lesson_id)
        assert result.score.correct_count == 3
        assert result.observations == ()

    asyncio.run(run())


@pytest.mark.parametrize("tracker_failure", [False, True])
def test_incorrect_answers_batch_and_feedback_failure_preserves_score(
    learning_context, quiz_payload, tracker_failure
):
    class FeedbackProvider(WorkflowProvider):
        async def generate_structured(self, request, response_model):
            reply = await super().generate_structured(request, response_model)
            if response_model.__name__ == "ObservationBatch" and tracker_failure:
                raise ProviderError(Outcome.RATE_LIMIT)
            return reply

    async def run():
        provider = FeedbackProvider(quiz_payload)
        engine = create_engine(provider, InMemorySaver())
        lesson = await engine.start_lesson(learning_context)
        await engine.submit_answers(lesson.lesson_id, answers_for(lesson, "DBD"))
        result = await engine.get_assessment(lesson.lesson_id)
        assert result.score.correct_count == 1
        assert provider.calls.count("ObservationBatch") == 1
        assert len(provider.requests["ObservationBatch"]["incorrect"]) == 2
        if tracker_failure:
            assert result.observations == ()
            assert result.feedback_failure.category == "rate_limit"
        else:
            assert [row.evidence.question_id for row in result.observations] == [
                lesson.quiz.questions[0].id,
                lesson.quiz.questions[2].id,
            ]
            assert result.feedback_failure is None

    asyncio.run(run())


@pytest.mark.parametrize(
    ("operation", "status", "stage", "category"),
    [
        ("teach", Outcome.TIMEOUT, "teach", "timeout"),
        ("QuizDraft", Outcome.SCHEMA_VALIDATION, "quiz", "schema_validation"),
        ("DoubtDraft", Outcome.RATE_LIMIT, "classmate", "rate_limit"),
        ("DoubtAnswers", Outcome.UNAVAILABLE, "answer_doubts", "unavailable"),
    ],
)
def test_generation_failure_is_normalized(
    learning_context, quiz_payload, operation, status, stage, category
):
    class FailingProvider(WorkflowProvider):
        async def generate_text(self, request):
            if operation == "teach":
                raise ProviderError(status)
            return await super().generate_text(request)

        async def generate_structured(self, request, response_model):
            if operation == response_model.__name__:
                raise ProviderError(status)
            return await super().generate_structured(request, response_model)

    async def run():
        provider = FailingProvider(quiz_payload)
        engine = create_engine(provider, InMemorySaver())
        lesson = await engine.start_lesson(learning_context)
        assert lesson.status == LessonStatus.FAILED
        assert lesson.failure.stage == stage
        assert lesson.failure.category == category
        assert lesson.quiz is None
        checkpoint = await engine._graph.aget_state(_thread_config(lesson.lesson_id))
        assert not checkpoint.interrupts
        if operation in {"QuizDraft", "DoubtDraft"}:
            assert "DoubtAnswers" not in provider.calls
            surviving_key = "quiz" if operation == "DoubtDraft" else "doubts"
            assert surviving_key in checkpoint.values
        with pytest.raises(WorkflowError) as error:
            await engine.submit_answers(lesson.lesson_id, ())
        assert error.value.code == WorkflowErrorCode.NOT_READY

    asyncio.run(run())


def test_cancellation_after_grading_resumes_only_feedback(learning_context, quiz_payload):
    async def run():
        started = asyncio.Event()
        block = True

        class BlockingProvider(WorkflowProvider):
            async def generate_structured(self, request, response_model):
                if response_model.__name__ == "ObservationBatch" and block:
                    started.set()
                    await asyncio.Event().wait()
                return await super().generate_structured(request, response_model)

        provider = BlockingProvider(quiz_payload)
        tracker = CountingTracker(provider)
        engine = create_engine(provider, InMemorySaver(), tracker)
        lesson = await engine.start_lesson(learning_context)
        answers = answers_for(lesson, "DBC")
        task = asyncio.create_task(engine.submit_answers(lesson.lesson_id, answers))
        await asyncio.wait_for(started.wait(), 3)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert await engine.get_status(lesson.lesson_id) == LessonStatus.GRADING
        with pytest.raises(WorkflowError) as error:
            await engine.submit_answers(lesson.lesson_id, answers_for(lesson))
        assert error.value.code == WorkflowErrorCode.CONFLICT
        block = False
        await engine.submit_answers(lesson.lesson_id, answers)
        assert tracker.grade_calls == 1
        assert provider.calls.count("teach") == 1
        assert (await engine.get_assessment(lesson.lesson_id)).score.correct_count == 2

    asyncio.run(run())


def test_unknown_lesson_and_checkpointer_failure(learning_context, quiz_payload):
    class BrokenSaver(InMemorySaver):
        async def aget_tuple(self, config):
            raise OSError("private storage details")

    class BrokenWriteSaver(InMemorySaver):
        async def aput(self, config, checkpoint, metadata, new_versions):
            raise OSError("private storage details")

    async def run():
        provider = WorkflowProvider(quiz_payload)
        missing = create_engine(provider, InMemorySaver())
        with pytest.raises(WorkflowError) as error:
            await missing.get_lesson(uuid4())
        assert error.value.code == WorkflowErrorCode.NOT_FOUND
        for saver in (BrokenSaver(), BrokenWriteSaver()):
            with pytest.raises(WorkflowError) as error:
                await create_engine(provider, saver).start_lesson(learning_context)
            assert error.value.code == WorkflowErrorCode.CHECKPOINT_FAILURE
            assert "private" not in str(error.value)

    asyncio.run(run())


def test_sqlite_resource_is_closed(tmp_path):
    async def run():
        async with open_sqlite_checkpoints(tmp_path / "workflow.sqlite") as saver:
            await saver.setup()
        with pytest.raises(ValueError, match="no active connection"):
            await saver.conn.execute("SELECT 1")

    asyncio.run(run())


def _process(backend, action, lesson_id, case, checkpoint):
    run = subprocess.run(
        [
            os.environ.get("CHECKPOINT_WRITER_PYTHON", sys.executable)
            if action == "start"
            else sys.executable,
            "-c",
            "import runpy; runpy.run_path('tests/workflow_support.py', run_name='__main__')",
            backend,
            action,
            str(lesson_id),
            str(case),
            str(checkpoint),
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert run.returncode == 0, run.stderr
    return json.loads(run.stdout)


def _restart_test(tmp_path, backend, learning_context, quiz_payload):
    case = tmp_path / "synthetic.json"
    case.write_text(
        json.dumps({"context": learning_context.model_dump(mode="json"), "quiz": quiz_payload}),
        encoding="utf-8",
    )
    checkpoint = tmp_path / "workflow.sqlite"
    lesson_id = uuid4()
    try:
        paused = _process(backend, "start", lesson_id, case, checkpoint)
        assert paused["status"] == "awaiting_answers"
        assert_learner_safe(paused)
        completed = _process(backend, "resume", lesson_id, case, checkpoint)
        assert completed["score"]["correct_count"] == 3
        assert completed["observations"] == []
        assert completed["lesson_id"] == str(lesson_id)
    finally:
        if backend == "postgres":
            _process(backend, "delete", lesson_id, case, checkpoint)


def test_sqlite_classroom_restart(tmp_path, learning_context, quiz_payload):
    _restart_test(tmp_path, "sqlite", learning_context, quiz_payload)


@pytest.mark.postgres
@pytest.mark.skipif(not os.getenv("TEST_POSTGRES_DSN"), reason="TEST_POSTGRES_DSN missing")
def test_postgres_classroom_restart(tmp_path, learning_context, quiz_payload):
    _restart_test(tmp_path, "postgres", learning_context, quiz_payload)
