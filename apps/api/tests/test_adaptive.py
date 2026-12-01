import asyncio
import json
from copy import deepcopy
from datetime import UTC, datetime
from uuid import uuid4

import pytest
from langgraph.checkpoint.memory import InMemorySaver
from sqlalchemy import update
from test_persistence import business_db as business_db
from test_persistence import run_case
from workflow_support import WorkflowProvider, answers_for, create_engine

from classroom.adaptive.catalog import MVP_CURRICULUM
from classroom.adaptive.service import AdaptiveClassroom
from classroom.domain.assessment import MisconceptionObservation
from classroom.domain.lesson import StudentLearningContext
from classroom.providers.contracts import Outcome, ProviderError
from classroom.storage.assessment import AssessmentRepository
from classroom.storage.catalog import CatalogRepository
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.database import open_business_database
from classroom.storage.memory import MemoryRepository
from classroom.storage.models import Answer, Observation
from classroom.storage.service import PersistentClassroom, StudentMemoryService
from classroom.workflow.checkpoints import (
    initialize_postgres_checkpoints,
    open_postgres_checkpoints,
    open_sqlite_checkpoints,
)
from classroom.workflow.contracts import CompletedAssessment, LessonStatus


@pytest.fixture
def power_quiz():
    return {
        "questions": [
            {
                "concept_id": "current",
                "stem": "A lamp uses six coulombs in three seconds. What is the current?",
                "options": ["Two amperes", "Three amperes", "Six amperes", "Nine amperes"],
                "correct": "A",
            },
            {
                "concept_id": "electric-power",
                "stem": "Which quantity tells you how quickly an appliance uses energy?",
                "options": ["Its mass", "Its power", "Its length", "Its temperature"],
                "correct": "B",
            },
            {
                "concept_id": "voltage",
                "stem": "What kind of difference does a voltmeter measure across a lamp?",
                "options": ["Mass difference", "Speed difference", "Potential difference", "Time"],
                "correct": "C",
            },
        ]
    }


@pytest.fixture
def light_quiz():
    return {
        "questions": [
            {
                "concept_id": "light-reflection",
                "stem": "What is the reflected angle when incidence is twenty degrees?",
                "options": ["Twenty", "Ten", "Forty", "Seventy"],
                "correct": "A",
            },
            {
                "concept_id": "light-reflection",
                "stem": "Which everyday surface produces a clear reflected image?",
                "options": ["Cardboard", "Smooth mirror", "Painted paper", "Chalk"],
                "correct": "B",
            },
            {
                "concept_id": "light-reflection",
                "stem": "From which line do you measure angles of incidence?",
                "options": ["Floor", "Horizon", "Normal", "Ray"],
                "correct": "C",
            },
        ]
    }


def compose(sessions, provider, saver, repository=None):
    catalog = CatalogRepository(sessions)
    memory = MemoryRepository(sessions)
    repo = repository or AssessmentRepository(sessions)
    engine = create_engine(provider, saver)
    clearing = StudentMemoryService(memory, engine)
    service = PersistentClassroom(repo, clearing, engine)
    adaptive = AdaptiveClassroom(catalog, memory, service)
    return catalog, memory, repo, clearing, service, adaptive


async def prepare(sessions, provider, saver=None, repository=None):
    bundle = compose(
        sessions, provider, saver if saver is not None else InMemorySaver(), repository
    )
    catalog, _, _, _, _, adaptive = bundle
    owner = uuid4()
    await catalog.create_learner(owner)
    await adaptive.install_catalog()
    return owner, bundle


async def missed_current(owner, adaptive, service):
    lesson = await adaptive.start_lesson(owner, "ohms-law")
    result = await service.submit_answers(owner, lesson.lesson_id, answers_for(lesson, "DBC"))
    assert result.score.correct_count == 2
    return lesson, result


def test_curriculum_is_bounded_reviewed_and_directional():
    power, exact, related = MVP_CURRICULUM.topic("electric-power")
    assert exact == ("electric-power",)
    assert related == ("current", "ohms-law", "resistance", "voltage")
    assert tuple(item.id for item in power.concepts) == (*exact, *related)
    assert "ohms-law" not in MVP_CURRICULUM.topic("electric-circuits")[2]
    assert MVP_CURRICULUM.topic("light-reflection")[2] == ()


@pytest.mark.parametrize("outcome", ["correct", "incorrect", "unrelated", "feedback-failure"])
def test_two_lessons_adaptive_retest(business_db, quiz_payload, power_quiz, light_quiz, outcome):
    class MaybeFailFeedback(WorkflowProvider):
        fail_feedback = False

        async def generate_structured(self, request, response_model):
            if self.fail_feedback and response_model.__name__ == "ObservationBatch":
                raise ProviderError(Outcome.TIMEOUT)
            return await super().generate_structured(request, response_model)

    async def run():
        async with open_business_database(business_db[1]) as sessions:
            provider = MaybeFailFeedback(quiz_payload)
            owner, (_, memory, _, _, service, adaptive) = await prepare(sessions, provider)
            first_context = await adaptive.build_context(owner, "ohms-law")
            assert first_context.previous_misconceptions == ()
            first, result = await missed_current(owner, adaptive, service)
            assert not first.adaptation.personalized
            assert not first.adaptation.includes_targeted_retest
            assert result.observations[0].status == "inferred"
            assert result.retest is not None and result.retest.revision_may_help
            assert not result.retest.includes_targeted_retest
            (note,) = await memory.list_observations(owner)
            provider.quiz = light_quiz if outcome == "unrelated" else power_quiz
            topic = "light-reflection" if outcome == "unrelated" else "electric-power"
            second = await adaptive.start_lesson(owner, topic)
            target_expected = outcome != "unrelated"
            assert second.adaptation.personalized == target_expected
            assert second.adaptation.prior_observations_available == target_expected
            assert second.adaptation.includes_targeted_retest == target_expected
            serialized = second.model_dump_json()
            assert str(note.id) not in serialized
            assert "answer_key" not in serialized
            assert "thread_id" not in serialized
            assert str(note.id) not in json.dumps(provider.requests["QuizDraft"])
            expected_notes = (
                [{"concept_id": "current", "note": note.note}] if target_expected else []
            )
            assert provider.requests["teach"]["previous_misconceptions"] == expected_notes
            if target_expected:
                assert second.quiz.questions[0].concept_id == "current"
                assert second.quiz.questions[0].stem != first.quiz.questions[0].stem
            choose = {
                "correct": "ABC",
                "incorrect": "DBC",
                "unrelated": "ABC",
                "feedback-failure": "ADC",
            }[outcome]
            provider.fail_feedback = outcome == "feedback-failure"
            answers = answers_for(second, choose)
            completed = await service.submit_answers(owner, second.lesson_id, answers)
            replay = await service.submit_answers(owner, second.lesson_id, answers[::-1])
            assert replay == completed
            assert completed.retest.includes_targeted_retest == target_expected
            assert completed.retest.observation_resolved == (
                outcome in {"correct", "feedback-failure"}
            )
            assert completed.retest.revision_may_help == (
                outcome in {"incorrect", "feedback-failure"}
            )
            observations = await memory.list_observations(owner)
            original = next(item for item in observations if item.id == note.id)
            if outcome in {"correct", "feedback-failure"}:
                assert original.status == "resolved"
                assert (
                    await adaptive.build_context(owner, "electric-power")
                ).previous_misconceptions == ()
            else:
                assert original.status == "unresolved"
                assert len(observations) == (2 if outcome == "incorrect" else 1)
            if outcome == "feedback-failure":
                assert completed.feedback_status == "unavailable"
                assert completed.score.correct_count == 2

    run_case(business_db, run)


def test_recall_exact_then_related_filters_and_stable_limit(business_db, quiz_payload, power_quiz):
    async def run():
        async with open_business_database(business_db[1]) as sessions:
            provider = WorkflowProvider(power_quiz)
            owner, (catalog, memory, _, _, service, adaptive) = await prepare(sessions, provider)
            other = uuid4()
            await catalog.create_learner(other)
            power_topic = await catalog.get_topic("electric-power")
            power = await service.start_lesson(owner, StudentLearningContext(topic=power_topic))
            await service.submit_answers(owner, power.lesson_id, answers_for(power, "ADC"))
            (exact,) = await memory.list_observations(owner)

            provider.quiz = quiz_payload
            ohms_topic = await catalog.get_topic("ohms-law")
            first = await service.start_lesson(owner, StudentLearningContext(topic=ohms_topic))
            await service.submit_answers(owner, first.lesson_id, answers_for(first, "DDD"))
            second = await service.start_lesson(owner, StudentLearningContext(topic=ohms_topic))
            invalid = await service.submit_answers(
                owner, second.lesson_id, answers_for(second, "DBC")
            )
            foreign = await service.start_lesson(other, StudentLearningContext(topic=ohms_topic))
            await service.submit_answers(other, foreign.lesson_id, answers_for(foreign, "DBC"))

            # A retained but contradictory evidence row must never be recalled.
            async with sessions.begin() as session:
                await session.execute(
                    update(Answer)
                    .where(
                        Answer.submission_id == invalid.submission_id, Answer.is_correct.is_(False)
                    )
                    .values(is_correct=True)
                )
                await session.execute(
                    update(Observation)
                    .where(Observation.owner_id == owner, Observation.lesson_id == first.lesson_id)
                    .values(created_at=datetime(2026, 1, 2, tzinfo=UTC))
                )

            async with sessions.begin() as session:
                await session.execute(
                    update(Observation)
                    .where(Observation.id == exact.id)
                    .values(created_at=datetime(2026, 1, 1, tzinfo=UTC))
                )
            rows = await memory.list_observations(owner)
            tied = sorted(
                (item.id for item in rows if item.lesson_id == first.lesson_id), reverse=True
            )
            recalled = await adaptive.build_context(owner, "electric-power")
            plan = recalled.adaptive_recall
            assert plan.observation_ids == (exact.id, *tied[:2])
            assert plan.primary_target.observation_id == exact.id
            assert plan.catalog_version == MVP_CURRICULUM.version
            calls = len(provider.calls)
            with pytest.raises(StorageError) as error:
                await service.start_lesson(other, recalled, expected_epoch=0)
            assert error.value.code == StorageCode.INVALID_INPUT
            assert len(provider.calls) == calls
            assert len(plan.observation_ids) == 3
            assert set(plan.observation_ids).isdisjoint(
                item.id for item in await memory.list_observations(other)
            )
            assert not (
                await adaptive.build_context(owner, "light-reflection")
            ).previous_misconceptions

    run_case(business_db, run)


@pytest.mark.parametrize("kind", ["copied-stem", "copied-options", "wrong-concept"])
def test_targeted_quiz_regeneration_fails_safely(business_db, quiz_payload, power_quiz, kind):
    async def run():
        async with open_business_database(business_db[1]) as sessions:
            provider = WorkflowProvider(quiz_payload)
            owner, (_, memory, _, _, service, adaptive) = await prepare(sessions, provider)
            await missed_current(owner, adaptive, service)
            provider.quiz = deepcopy(power_quiz)
            first = provider.quiz["questions"][0]
            if kind == "copied-stem":
                first["stem"] = quiz_payload["questions"][0]["stem"]
            elif kind == "copied-options":
                first["options"] = list(reversed(quiz_payload["questions"][0]["options"]))
            else:
                first["concept_id"] = "electric-power"
            calls = provider.calls.count("QuizDraft")
            second = await adaptive.start_lesson(owner, "electric-power")
            assert second.status == LessonStatus.FAILED
            assert second.failure.stage == "quiz"
            assert second.quiz is None
            assert provider.calls.count("QuizDraft") - calls == 2
            assert (await memory.list_observations(owner))[0].status == "unresolved"

    run_case(business_db, run)


def test_invalid_target_rejected_atomically(business_db, quiz_payload, power_quiz):
    class InvalidTargetRepository(AssessmentRepository):
        corrupt = False

        async def publish(self, owner, lesson_id, quiz, view, *, primary_retest_id=None):
            return await super().publish(
                owner,
                lesson_id,
                quiz,
                view,
                primary_retest_id=uuid4() if self.corrupt else primary_retest_id,
            )

    async def run():
        async with open_business_database(business_db[1]) as sessions:
            repo = InvalidTargetRepository(sessions)
            provider = WorkflowProvider(quiz_payload)
            owner, (_, _, _, _, service, adaptive) = await prepare(
                sessions, provider, repository=repo
            )
            await missed_current(owner, adaptive, service)
            repo.corrupt = True
            provider.quiz = power_quiz
            lesson_id = uuid4()
            with pytest.raises(StorageError) as error:
                await adaptive.start_lesson(owner, "electric-power", lesson_id=lesson_id)
            assert error.value.code == StorageCode.INVALID_INPUT
            assert (await repo.get_lesson(owner, lesson_id)).status == "created"
            assert (await service.get_lesson(owner, lesson_id)).quiz is None
            repo.corrupt = False
            calls = len(provider.calls)
            resumed = await adaptive.start_lesson(owner, "electric-power", lesson_id=lesson_id)
            assert resumed.adaptation.includes_targeted_retest
            assert len(provider.calls) == calls

    run_case(business_db, run)


@pytest.mark.parametrize("concurrent", [False, True])
def test_older_late_feedback_is_suppressed_and_newer_evidence_is_preserved(
    business_db, quiz_payload, power_quiz, concurrent
):
    async def run():
        async with open_business_database(business_db[1]) as sessions:
            provider = WorkflowProvider(quiz_payload)
            owner, (catalog, memory, repo, _, service, adaptive) = await prepare(sessions, provider)
            origin, _ = await missed_current(owner, adaptive, service)
            generic = StudentLearningContext(topic=await catalog.get_topic("ohms-law"))
            early = await service.start_lesson(owner, generic)
            await repo.accept_submission(owner, early.lesson_id, answers_for(early, "DBC"))

            provider.quiz = power_quiz
            retest = await adaptive.start_lesson(owner, "electric-power")
            await repo.accept_submission(owner, retest.lesson_id, answers_for(retest))

            provider.quiz = quiz_payload
            newest = await service.start_lesson(owner, generic)
            await service.submit_answers(owner, newest.lesson_id, answers_for(newest, "DBC"))
            if concurrent:
                early_score = (await repo.get_assessment(owner, early.lesson_id)).score
                retest_score = (await repo.get_assessment(owner, retest.lesson_id)).score
                earlier = CompletedAssessment(
                    lesson_id=early.lesson_id,
                    score=early_score,
                    observations=(
                        MisconceptionObservation(
                            evidence=early_score.results[0],
                            possible_misconception="The relationship may be reversed.",
                            correction="Compare current with voltage.",
                        ),
                    ),
                )
                correct = CompletedAssessment(
                    lesson_id=retest.lesson_id, score=retest_score, observations=()
                )
                outcome, _ = await asyncio.gather(
                    repo.finalize(owner, correct),
                    AssessmentRepository(sessions).finalize(owner, earlier),
                )
            else:
                outcome = await service.resume_accepted(owner, retest.lesson_id)
                await service.resume_accepted(owner, early.lesson_id)
            assert outcome.retest.observation_resolved
            rows = await memory.list_observations(owner)
            assert {item.lesson_id: item.status for item in rows} == {
                origin.lesson_id: "resolved",
                early.lesson_id: "resolved",
                newest.lesson_id: "unresolved",
            }
            context = await adaptive.build_context(owner, "electric-power")
            assert context.adaptive_recall.observation_ids == (
                next(item.id for item in rows if item.lesson_id == newest.lesson_id),
            )

    run_case(business_db, run)


def test_clear_after_recall_blocks_stale_start_and_retest_resume(
    business_db, quiz_payload, power_quiz
):
    class FailingDeletion(InMemorySaver):
        blocked = True

        async def adelete_thread(self, thread_id):
            if self.blocked:
                raise OSError("simulated unavailable checkpoint")
            await super().adelete_thread(thread_id)

    async def run():
        async with open_business_database(business_db[1]) as sessions:
            saver = FailingDeletion()
            provider = WorkflowProvider(quiz_payload)
            owner, (_, memory, repo, clearing, service, adaptive) = await prepare(
                sessions, provider, saver
            )
            await missed_current(owner, adaptive, service)
            snapshot = await adaptive.build_context(owner, "electric-power")
            provider.quiz = power_quiz
            retest = await adaptive.start_lesson(owner, "electric-power")
            await repo.accept_submission(owner, retest.lesson_id, answers_for(retest))
            cleared = await clearing.clear_memory(owner)
            assert cleared.memory_epoch == 1
            assert cleared.checkpoint_cleanup_pending
            with pytest.raises(StorageError) as error:
                await service.start_lesson(owner, snapshot, expected_epoch=0)
            assert error.value.code == StorageCode.STALE_EPOCH
            with pytest.raises(StorageError) as error:
                await service.resume_accepted(owner, retest.lesson_id)
            assert error.value.code == StorageCode.STALE_EPOCH
            assert await memory.list_observations(owner) == ()
            assert not (
                await adaptive.build_context(owner, "electric-power")
            ).previous_misconceptions
            saver.blocked = False
            assert not await clearing.retry_checkpoint_cleanup(owner)

    run_case(business_db, run)


def test_adaptive_resume_with_reopened_checkpoint(business_db, tmp_path, quiz_payload, power_quiz):
    async def run():
        async with open_business_database(business_db[1]) as sessions:
            checkpoint = tmp_path / "adaptive.sqlite"
            if business_db[0] == "postgres":
                dsn = (
                    business_db[1]
                    .set(drivername="postgresql")
                    .render_as_string(hide_password=False)
                )
                await initialize_postgres_checkpoints(dsn)

                def checkpoints():
                    return open_postgres_checkpoints(dsn)
            else:

                def checkpoints():
                    return open_sqlite_checkpoints(checkpoint)

            async with checkpoints() as saver:
                provider = WorkflowProvider(quiz_payload)
                owner, (_, memory, repo, _, service, adaptive) = await prepare(
                    sessions, provider, saver
                )
                await missed_current(owner, adaptive, service)
                provider.quiz = power_quiz
                retest = await adaptive.start_lesson(owner, "electric-power")
                await repo.accept_submission(owner, retest.lesson_id, answers_for(retest))

            async with checkpoints() as saver:
                provider = WorkflowProvider(reject_calls=True)
                _, _, _, _, service, _ = compose(sessions, provider, saver)
                restored = await service.resume_accepted(owner, retest.lesson_id)
                assert restored.retest.observation_resolved
                assert restored.score.correct_count == 3
                assert (await memory.list_observations(owner))[0].status == "resolved"
                assert not provider.calls

    run_case(business_db, run)
