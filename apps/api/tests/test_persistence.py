import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from langgraph.checkpoint.memory import InMemorySaver
from sqlalchemy import create_engine, func, insert, inspect, select, text, update
from sqlalchemy.engine import make_url
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.schema import CreateSchema, DropSchema
from workflow_support import WorkflowProvider, answers_for
from workflow_support import create_engine as create_workflow_engine

from classroom.db_runtime import run_database_task
from classroom.domain.lesson import StudentLearningContext
from classroom.providers.contracts import Outcome, ProviderError
from classroom.storage.assessment import AssessmentRepository
from classroom.storage.catalog import CatalogRepository
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.database import open_business_database
from classroom.storage.memory import MemoryRepository
from classroom.storage.models import Answer, Assessment, Base, Observation, Quiz, Submission
from classroom.storage.service import PersistentClassroom, StudentMemoryService
from classroom.workflow.contracts import LessonStatus, WorkflowError, WorkflowErrorCode

INI = Path(__file__).resolve().parents[1] / "alembic.ini"


@pytest.fixture(params=["sqlite", pytest.param("postgres", marks=pytest.mark.postgres)])
def business_db(request, tmp_path, monkeypatch):
    if request.param == "sqlite":
        database = (tmp_path / "business.sqlite").as_posix()
        url = make_url(f"sqlite+aiosqlite:///{database}")
        inspection_url = url.set(drivername="sqlite")
        admin = schema = None
    else:
        dsn = os.getenv("TEST_POSTGRES_DSN")
        if not dsn:
            pytest.skip("TEST_POSTGRES_DSN missing")
        root = make_url(dsn).set(drivername="postgresql+psycopg")
        schema = f"phase2d_test_{uuid4().hex}"
        admin = create_engine(root)
        with admin.begin() as connection:
            connection.execute(CreateSchema(schema))
        url = root.update_query_dict({"options": f"-csearch_path={schema}"})
        inspection_url = url

    monkeypatch.setenv("DATABASE_URL", url.render_as_string(hide_password=False))
    try:
        config = Config(str(INI))
        command.upgrade(config, "0001_foundation")
        inspection_engine = create_engine(inspection_url)
        try:
            with inspection_engine.connect() as connection:
                assert set(inspect(connection).get_table_names()) == {"alembic_version"}
            command.upgrade(config, "head")
            command.upgrade(config, "head")
            with inspection_engine.connect() as connection:
                database = inspect(connection)
                assert set(Base.metadata.tables) <= set(database.get_table_names())
                assert "ix_memory_recall" in {
                    index["name"] for index in database.get_indexes("memory_observations")
                }
        finally:
            inspection_engine.dispose()
        yield request.param, url
    finally:
        if admin is not None:
            with admin.begin() as connection:
                connection.execute(DropSchema(schema, cascade=True))
            admin.dispose()


def run_case(database, task):
    return run_database_task(task(), postgres=database[0] == "postgres")


async def setup(sessions, topic, provider, saver=None):
    catalog = CatalogRepository(sessions)
    owner, other = uuid4(), uuid4()
    await catalog.create_learner(owner)
    await catalog.create_learner(owner)
    await catalog.create_learner(other)
    await catalog.register_topic(topic, catalog_version="1")
    await catalog.register_topic(topic, catalog_version="1")
    assert await catalog.get_topic(topic.id) == topic
    engine = create_workflow_engine(provider, saver if saver is not None else InMemorySaver())
    repository = AssessmentRepository(sessions)
    memory = MemoryRepository(sessions)
    memory_service = StudentMemoryService(memory, engine)
    return (
        owner,
        other,
        repository,
        memory,
        memory_service,
        engine,
        PersistentClassroom(repository, memory_service, engine),
    )


def test_owned_lesson_and_immutable_publication(business_db, classroom_topic, quiz_payload):
    async def run():
        async with open_business_database(business_db[1]) as sessions:
            provider = WorkflowProvider(quiz_payload)
            owner, other, repo, memory, _, engine, service = await setup(
                sessions, classroom_topic, provider
            )
            assert await memory.get_epoch(owner) == 0
            context = StudentLearningContext(topic=classroom_topic)
            paused = await service.start_lesson(owner, context)
            assert paused.status == LessonStatus.AWAITING_ANSWERS
            assert (await repo.get_lesson(owner, paused.lesson_id)).status == "published"
            safe = (await service.get_lesson(owner, paused.lesson_id)).model_dump_json()
            assert "answer_key" not in safe
            assert "thread_id" not in safe
            quiz = await engine.get_private_quiz(paused.lesson_id)
            await repo.publish(owner, paused.lesson_id, quiz, paused)
            changed_item = quiz.questions[0].model_copy(
                update={"answer_key": quiz.questions[1].answer_key}
            )
            changed = quiz.model_copy(update={"questions": (changed_item, *quiz.questions[1:])})
            with pytest.raises(StorageError) as error:
                await repo.publish(owner, paused.lesson_id, changed, paused)
            assert error.value.code == StorageCode.CONFLICT
            for foreign_operation in (
                service.get_lesson(other, paused.lesson_id),
                service.submit_answers(other, paused.lesson_id, answers_for(paused)),
                repo.publish(other, paused.lesson_id, quiz, paused),
                service.get_assessment(other, paused.lesson_id),
            ):
                with pytest.raises(StorageError) as error:
                    await foreign_operation
                assert error.value.code == StorageCode.NOT_FOUND
            assert await service.start_lesson(owner, context, lesson_id=paused.lesson_id) == paused
            assert provider.calls.count("teach") == 1

    run_case(business_db, run)


def test_concurrent_sessions_and_evidence_uniqueness(business_db, classroom_topic, quiz_payload):
    async def run():
        async with open_business_database(business_db[1]) as sessions:
            owner, other, repo, memory, _, engine, service = await setup(
                sessions, classroom_topic, WorkflowProvider(quiz_payload)
            )
            paused = await service.start_lesson(
                owner, StudentLearningContext(topic=classroom_topic)
            )
            lesson_id = paused.lesson_id
            answers = answers_for(paused, "DBC")
            with pytest.raises(StorageError) as error:
                await repo.accept_submission(owner, lesson_id, answers[:1])
            assert error.value.code == StorageCode.INVALID_INPUT

            accepted, replay = await asyncio.gather(
                repo.accept_submission(owner, lesson_id, answers),
                AssessmentRepository(sessions).accept_submission(owner, lesson_id, answers[::-1]),
            )
            assert accepted == replay
            with pytest.raises(StorageError) as error:
                await repo.accept_submission(owner, lesson_id, answers_for(paused))
            assert error.value.code == StorageCode.CONFLICT
            pending = await repo.get_assessment(owner, lesson_id)
            assert pending.score.correct_count == 2
            assert pending.feedback_status == "pending"
            await engine.submit_answers(lesson_id, answers)
            actual = await engine.get_assessment(lesson_id)
            meta = await engine.get_feedback_metadata(lesson_id)
            a, b = await asyncio.gather(
                repo.finalize(owner, actual, metadata=meta),
                AssessmentRepository(sessions).finalize(owner, actual, metadata=meta),
            )
            assert a == b
            items = await memory.list_observations(owner, concept_id="current", status="unresolved")
            assert len(items) == 1
            assert items[0].submission_id == accepted.id
            assert items[0].question_id == paused.quiz.questions[0].id
            assert items[0].status == "unresolved"
            assert items[0].model_id == "synthetic"
            assert items[0].prompt_version == "1.0"
            assert items[0].created_at.utcoffset().total_seconds() == 0
            assert len(a.observations) == 1
            assert a.observations[0].correction == "Use the circuit rule."
            assert items[0].note == a.observations[0].possible_misconception
            assert await memory.list_observations(other) == ()
            with pytest.raises(StorageError) as error:
                await repo.finalize(other, actual, metadata=meta)
            assert error.value.code == StorageCode.NOT_FOUND
            async with sessions() as session:
                for entity, expected in (
                    (Submission, 1),
                    (Answer, 3),
                    (Assessment, 1),
                    (Observation, 1),
                ):
                    assert (
                        await session.scalar(select(func.count()).select_from(entity)) == expected
                    )

    run_case(business_db, run)


def test_foreign_keys_and_transaction_rollback(business_db, classroom_topic, quiz_payload):
    async def run():
        async with open_business_database(business_db[1]) as sessions:
            owner, other, repo, _, _, engine, _ = await setup(
                sessions, classroom_topic, WorkflowProvider(quiz_payload)
            )
            context = StudentLearningContext(topic=classroom_topic)
            lesson_id = uuid4()
            await repo.create_lesson(owner, lesson_id, context)
            paused = await engine.start_lesson(context, lesson_id=lesson_id)
            quiz = await engine.get_private_quiz(lesson_id)
            question = quiz.questions[0]
            bad = question.model_copy(
                update={"learner": question.learner.model_copy(update={"concept_id": "plant"})}
            )
            invalid = quiz.model_copy(update={"questions": (bad, *quiz.questions[1:])})
            invalid_view = paused.model_copy(update={"quiz": invalid.for_learner()})
            with pytest.raises(StorageError) as error:
                await repo.publish(owner, lesson_id, invalid, invalid_view)
            assert error.value.code == StorageCode.CONFLICT
            assert (await repo.get_lesson(owner, lesson_id)).status == "created"
            async with sessions() as session:
                assert await session.get(Quiz, lesson_id) is None

            await repo.publish(owner, lesson_id, quiz, paused)
            accepted = await repo.accept_submission(owner, lesson_id, answers_for(paused))
            with pytest.raises(IntegrityError):
                async with sessions.begin() as session:
                    await session.execute(
                        insert(Answer).values(
                            submission_id=accepted.id,
                            lesson_id=lesson_id,
                            owner_id=owner,
                            question_id=uuid4(),
                            selected_option_id="A",
                            is_correct=False,
                        )
                    )
            with pytest.raises(IntegrityError):
                async with sessions.begin() as session:
                    await session.execute(
                        update(Answer)
                        .where(Answer.submission_id == accepted.id)
                        .values(owner_id=other)
                    )
            assert (await repo.get_assessment(owner, lesson_id)).score.correct_count == 3

    run_case(business_db, run)


def test_epoch_clear_invalidates_checkpoints_and_retains_score(
    business_db, classroom_topic, quiz_payload
):
    class ToggleDeletion(InMemorySaver):
        fail = True

        async def adelete_thread(self, thread_id):
            if self.fail:
                raise OSError("simulated unavailable checkpoint")
            await super().adelete_thread(thread_id)

    async def run():
        async with open_business_database(business_db[1]) as sessions:
            saver = ToggleDeletion()
            owner, other, repo, memory, clearing, engine, service = await setup(
                sessions, classroom_topic, WorkflowProvider(quiz_payload), saver
            )
            context = StudentLearningContext(topic=classroom_topic)
            finished = await service.start_lesson(owner, context)
            await service.submit_answers(owner, finished.lesson_id, answers_for(finished, "DBC"))
            paused = await service.start_lesson(owner, context)
            other_lesson = await service.start_lesson(other, context)
            assert (await clearing.clear_memory(other)).memory_epoch == 1
            assert (await repo.get_lesson(owner, paused.lesson_id)).status == "published"
            result = await clearing.clear_memory(owner)
            assert result.memory_epoch == 1
            assert result.checkpoint_cleanup_pending
            assert await memory.list_observations(owner) == ()
            for operation in (
                service.submit_answers(owner, paused.lesson_id, answers_for(paused)),
                service.get_lesson(owner, paused.lesson_id),
                repo.finalize(owner, await engine.get_assessment(finished.lesson_id)),
            ):
                with pytest.raises(StorageError) as error:
                    await operation
                assert error.value.code == StorageCode.STALE_EPOCH
            score = await service.get_assessment(owner, finished.lesson_id)
            assert score.score.correct_count == 2
            assert score.feedback_status == "cleared"
            assert not score.observations
            assert (await service.get_lesson(owner, finished.lesson_id)).explanation is None

            stale = StudentLearningContext(
                topic=classroom_topic,
                previous_misconceptions=[{"concept_id": "current", "note": "Stale context"}],
            )
            with pytest.raises(StorageError) as error:
                await service.start_lesson(owner, stale, expected_epoch=0)
            assert error.value.code == StorageCode.STALE_EPOCH

            saver.fail = False
            assert not await clearing.retry_checkpoint_cleanup(owner)
            assert await memory.pending_checkpoint_cleanup(owner) == ()
            for lesson in (paused, finished):
                with pytest.raises(WorkflowError) as error:
                    await engine.get_lesson(lesson.lesson_id)
                assert error.value.code == WorkflowErrorCode.NOT_FOUND
            assert (await repo.get_lesson(other, other_lesson.lesson_id)).status == "invalidated"

    run_case(business_db, run)


def test_clear_serializes_with_feedback_without_holding_database_lock(
    business_db, classroom_topic, quiz_payload
):
    async def run():
        feedback_started = asyncio.Event()
        release = asyncio.Event()

        class BlockFeedback(WorkflowProvider):
            async def generate_structured(self, request, response_model):
                if response_model.__name__ == "ObservationBatch":
                    feedback_started.set()
                    await release.wait()
                return await super().generate_structured(request, response_model)

        async with open_business_database(business_db[1]) as sessions:
            owner, _, repo, memory, clearing, _, service = await setup(
                sessions, classroom_topic, BlockFeedback(quiz_payload)
            )
            paused = await service.start_lesson(
                owner, StudentLearningContext(topic=classroom_topic)
            )
            submit = asyncio.create_task(
                service.submit_answers(owner, paused.lesson_id, answers_for(paused, "DBC"))
            )
            clear = None
            try:
                await asyncio.wait_for(feedback_started.wait(), 5)
                # An independent write-locking transaction can read this learner during model I/O.
                await asyncio.wait_for(repo.require_active(owner, paused.lesson_id), 5)
                clear_started = asyncio.Event()

                async def clear_now():
                    clear_started.set()
                    return await clearing.clear_memory(owner)

                clear = asyncio.create_task(clear_now())
                await clear_started.wait()
                assert not clear.done()
                assert await memory.get_epoch(owner) == 0
            finally:
                release.set()
                await submit
                if clear is not None:
                    await clear
            assert await memory.get_epoch(owner) == 1
            assert not await memory.list_observations(owner)
            assert (await service.get_assessment(owner, paused.lesson_id)).score.correct_count == 2

    run_case(business_db, run)


def test_explicit_correct_retest_resolution(business_db, classroom_topic, quiz_payload):
    async def run():
        async with open_business_database(business_db[1]) as sessions:
            owner, other, _, memory, _, _, service = await setup(
                sessions, classroom_topic, WorkflowProvider(quiz_payload)
            )
            context = StudentLearningContext(topic=classroom_topic)
            origin = await service.start_lesson(owner, context)
            await service.submit_answers(owner, origin.lesson_id, answers_for(origin, "DBC"))
            (observation,) = await memory.list_observations(owner, limit=1)
            wrong = await service.start_lesson(owner, context)
            target_id = wrong.quiz.questions[0].id
            with pytest.raises(StorageError):
                await memory.bind_retest(other, wrong.lesson_id, target_id, observation.id)
            with pytest.raises(StorageError):
                await memory.bind_retest(
                    owner, wrong.lesson_id, wrong.quiz.questions[1].id, observation.id
                )
            await memory.bind_retest(owner, wrong.lesson_id, target_id, observation.id)
            await service.submit_answers(owner, wrong.lesson_id, answers_for(wrong, "DBC"))
            with pytest.raises(StorageError):
                await memory.resolve(owner, observation.id, wrong.lesson_id, target_id)

            successful = await service.start_lesson(owner, context)
            target_id = successful.quiz.questions[0].id
            await memory.bind_retest(owner, successful.lesson_id, target_id, observation.id)
            await service.submit_answers(owner, successful.lesson_id, answers_for(successful))
            resolved = await memory.resolve(owner, observation.id, successful.lesson_id, target_id)
            assert resolved.status == "resolved"
            assert resolved.resolved_at >= resolved.created_at
            assert await memory.resolve(owner, observation.id, successful.lesson_id, target_id) == (
                resolved
            )
            assert await memory.list_observations(owner, status="resolved") == (resolved,)
            assert len(await memory.list_observations(owner, status="unresolved")) == 1

    run_case(business_db, run)


def test_checkpoint_ahead_of_business_and_feedback_failure(
    business_db, classroom_topic, quiz_payload
):
    class FaultRepository(AssessmentRepository):
        fail_publish = True
        fail_finalize = True

        async def publish(self, *args):
            if self.fail_publish:
                self.fail_publish = False
                raise StorageError(StorageCode.UNAVAILABLE)
            return await super().publish(*args)

        async def finalize(self, *args, **kwargs):
            if self.fail_finalize:
                self.fail_finalize = False
                raise StorageError(StorageCode.UNAVAILABLE)
            return await super().finalize(*args, **kwargs)

    class FeedbackFailure(WorkflowProvider):
        async def generate_structured(self, request, response_model):
            if response_model.__name__ == "ObservationBatch":
                self.record("ObservationBatch", request)
                raise ProviderError(Outcome.TIMEOUT)
            return await super().generate_structured(request, response_model)

    async def run():
        async with open_business_database(business_db[1]) as sessions:
            provider = FeedbackFailure(quiz_payload)
            owner, _, _, memory, clearing, engine, _ = await setup(
                sessions, classroom_topic, provider
            )
            repo = FaultRepository(sessions)
            service = PersistentClassroom(repo, clearing, engine)
            context = StudentLearningContext(topic=classroom_topic)
            lesson_id = uuid4()
            with pytest.raises(StorageError):
                await service.start_lesson(owner, context, lesson_id=lesson_id)
            assert (await service.get_lesson(owner, lesson_id)).quiz is None
            paused = await service.start_lesson(owner, context, lesson_id=lesson_id)
            assert provider.calls.count("teach") == 1
            with pytest.raises(StorageError):
                await service.submit_answers(owner, lesson_id, answers_for(paused, "DBC"))
            assert (await service.get_assessment(owner, lesson_id)).score.correct_count == 2
            recovered = await service.resume_accepted(owner, lesson_id)
            assert recovered.score.correct_count == 2
            assert recovered.feedback_status == "unavailable"
            assert recovered.feedback_failure.category == "timeout"
            assert await memory.list_observations(owner) == ()
            assert provider.calls.count("ObservationBatch") == 1

    run_case(business_db, run)


def test_cross_process_business_and_checkpoint_recovery(
    business_db, tmp_path, classroom_topic, quiz_payload
):
    backend, url = business_db
    case = tmp_path / "case.json"
    case.write_text(
        json.dumps(
            {
                "owner": str(uuid4()),
                "lesson": str(uuid4()),
                "topic": classroom_topic.model_dump(mode="json"),
                "quiz": quiz_payload,
            }
        ),
        encoding="utf-8",
    )
    checkpoint = tmp_path / "graph.sqlite"

    def process(stage):
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                "import runpy,sys; sys.path.insert(0, 'tests'); "
                "runpy.run_path('tests/persistence_support.py', run_name='__main__')",
                backend,
                stage,
                str(case),
                str(checkpoint),
            ],
            env={**os.environ, "PHASE2D_TEST_URL": url.render_as_string(hide_password=False)},
            capture_output=True,
            text=True,
            timeout=90,
        )
        assert result.returncode == 0, result.stderr
        return json.loads(result.stdout)

    first = process("accept")
    second = process("resume")
    assert first["feedback_status"] == "pending"
    assert second["feedback_status"] == "not_needed"
    assert first["submission_id"] == second["submission_id"]
    assert second["score"]["correct_count"] == 3


def test_failed_sqlite_upgrade_leaves_foundation_revision(tmp_path, monkeypatch):
    file = (tmp_path / "migration-conflict.sqlite").as_posix()
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{file}")
    config = Config(str(INI))
    command.upgrade(config, "0001_foundation")
    engine = create_engine(f"sqlite:///{file}")
    try:
        with engine.begin() as connection:
            connection.execute(text("CREATE TABLE topics (id TEXT PRIMARY KEY)"))
        with pytest.raises(OperationalError):
            command.upgrade(config, "head")
        with engine.connect() as connection:
            revision = connection.scalar(text("SELECT version_num FROM alembic_version"))
            assert revision == "0001_foundation"
    finally:
        engine.dispose()
