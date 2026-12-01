from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from langgraph.checkpoint.memory import InMemorySaver
from sqlalchemy import update
from test_persistence import INI, run_case
from test_persistence import business_db as business_db
from workflow_support import WorkflowProvider, answers_for

from classroom.application import ApplicationError
from classroom.runtime import open_classroom_application
from classroom.storage.database import open_business_database
from classroom.storage.models import Question
from classroom.workflow.contracts import LessonStatus
from classroom.workflow.engine import _thread_config


def test_schema_has_no_drift(business_db):
    command.check(Config(str(INI)))


def test_classroom_application_lifecycle_and_isolation(business_db, quiz_payload):
    async def run():
        owner, other = uuid4(), uuid4()
        saver = InMemorySaver()
        provider = WorkflowProvider(quiz_payload)
        async with open_classroom_application(business_db[1], saver, provider) as app:
            with pytest.raises(ApplicationError, match="worker_busy"):
                async with open_classroom_application(business_db[1], saver, provider):
                    pytest.fail("A second classroom worker was admitted")
            await app.bootstrap_synthetic(owner)
            await app.bootstrap_synthetic(other)
            lesson = await app.start_lesson(owner, "ohms-law")
            assert lesson.status == LessonStatus.AWAITING_ANSWERS
            assert lesson.adaptation and not lesson.adaptation.personalized
            assert lesson.quiz
            assert "answer_key" not in lesson.model_dump_json()
            assert (await app.assessment_availability(owner, lesson.lesson_id)).state == "ready"
            with pytest.raises(ApplicationError, match="not_found"):
                await app.get_lesson(other, lesson.lesson_id)
            with pytest.raises(ApplicationError, match="not_found"):
                await app.assessment_availability(other, lesson.lesson_id)
            assert await app.history(other) == ()
            assert await app.memory(other) == ()
            answers = answers_for(lesson, "DDD")
            with pytest.raises(ApplicationError, match="not_found"):
                await app.submit_answers(other, lesson.lesson_id, answers)
            result = await app.submit_answers(owner, lesson.lesson_id, answers)
            calls = provider.calls.copy()
            assert await app.submit_answers(owner, lesson.lesson_id, answers) == result
            assert provider.calls == calls
            assert (await app.get_result(owner, lesson.lesson_id)) == result
            history = await app.history(owner)
            assert [entry.lesson_id for entry in history] == [lesson.lesson_id]
            summary = await app.memory(owner)
            assert len(summary) == len(result.feedback) > 0
            assert all("observation_id" not in entry.model_dump() for entry in summary)
            with pytest.raises(ApplicationError, match="not_found"):
                await app.get_result(other, lesson.lesson_id)
            assert await app.memory(other) == ()
        with pytest.raises(ApplicationError, match="worker_closed"):
            await app.history(owner)
        async with open_classroom_application(business_db[1], saver, provider) as reopened:
            assert await reopened.get_result(owner, lesson.lesson_id) == result

    run_case(business_db, run)


@pytest.mark.parametrize("fault", ["deleted", "key_mismatch"])
def test_unusable_checkpoint_preserves_accepted_grade(business_db, quiz_payload, fault):
    async def run():
        owner = uuid4()
        saver = InMemorySaver()
        provider = WorkflowProvider(quiz_payload)
        async with open_classroom_application(business_db[1], saver, provider) as app:
            await app.bootstrap_synthetic(owner)
            lesson = await app.start_lesson(owner, "ohms-law")
            if fault == "deleted":
                await saver.adelete_thread(
                    _thread_config(lesson.lesson_id)["configurable"]["thread_id"]
                )
            else:
                async with open_business_database(business_db[1]) as sessions:
                    async with sessions.begin() as session:
                        await session.execute(update(Question).values(correct_option_id="D"))
            assert (
                await app.assessment_availability(owner, lesson.lesson_id)
            ).state == "recovery_required"
            calls = provider.calls.copy()
            with pytest.raises(ApplicationError, match="recovery_required"):
                await app.submit_answers(owner, lesson.lesson_id, answers_for(lesson))
            with pytest.raises(ApplicationError, match="recovery_required"):
                await app.reconcile(owner, lesson.lesson_id)
            status = await app.assessment_availability(owner, lesson.lesson_id)
            assert (status.state, status.correct_count, status.total_count) == (
                "recovery_required",
                3 if fault == "deleted" else 0,
                3,
            )
            with pytest.raises(ApplicationError, match="not_ready"):
                await app.get_result(owner, lesson.lesson_id)
            assert provider.calls == calls
            assert await app.memory(owner) == ()

    run_case(business_db, run)
