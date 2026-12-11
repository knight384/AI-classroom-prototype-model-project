"""Server-clock, ownership and replay tests for persisted mock exams."""

import asyncio
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from test_persistence import business_db as business_db

from classroom.db_runtime import run_database_task
from classroom.storage.catalog import CatalogRepository
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.database import open_business_database
from classroom.storage.mock_exams import (
    MockAnswerCommand,
    MockAttempt,
    MockExamRepository,
    MockExamSetup,
    items,
)


def test_exam_snapshots_expiry_and_concurrent_submission(business_db, monkeypatch):
    stamp = datetime(2026, 12, 7, 9, tzinfo=UTC)
    monkeypatch.setattr("classroom.storage.mock_exams.now", lambda: stamp)

    async def run():
        nonlocal stamp
        async with open_business_database(business_db[1]) as sessions:
            owner, other = uuid4(), uuid4()
            await CatalogRepository(sessions).provision_learner(owner)
            await CatalogRepository(sessions).provision_learner(other)
            repo = MockExamRepository(sessions)
            setup = MockExamSetup(topics=("ohms-law",), difficulty="mixed", questions=3, minutes=5)
            with pytest.raises(StorageError) as invalid:
                await repo.start(owner, "bad", setup.model_copy(update={"questions": 10}))
            assert invalid.value.code == StorageCode.INVALID_INPUT
            first = await repo.start(owner, "start-1", setup)
            assert first.seconds_remaining == 300 and first.score is None
            assert all(
                set(question.model_dump()) == {"id", "topic", "prompt", "options"}
                for question in first.questions
            )
            assert await repo.start(owner, "start-1", setup) == first
            with pytest.raises(StorageError) as foreign:
                await repo.get(other, first.id)
            assert foreign.value.code == StorageCode.NOT_FOUND
            with pytest.raises(StorageError) as duplicate:
                await repo.start(owner, "too-many", setup)
            assert duplicate.value.code == StorageCode.CONFLICT
            with pytest.raises(StorageError) as malformed:
                await repo.record(
                    owner, first.id, MockAnswerCommand(revision=1, answers={uuid4(): uuid4()})
                )
            assert malformed.value.code == StorageCode.INVALID_INPUT

            async with sessions() as session:
                row = await session.get(MockAttempt, first.id)
                expected = {question.id: question.correct for question in items(row)}
            stamp += timedelta(seconds=35)
            body = MockAnswerCommand(revision=1, answers=expected)
            saved = await repo.record(owner, first.id, body)
            assert saved.answers == expected and saved.revision == 2
            assert (await repo.get(owner, first.id)).questions == first.questions
            with pytest.raises(StorageError) as stale:
                await repo.record(owner, first.id, body)
            assert stale.value.code == StorageCode.CONFLICT

            marks = body.model_copy(update={"revision": 2})
            a, b = await asyncio.gather(
                repo.record(owner, first.id, marks, "submit-a"),
                repo.record(owner, first.id, marks, "submit-b"),
            )
            assert a == b and a.score.correct == 3 and a.score.seconds_spent == 35
            assert a.score.topics[0].total == 3 and a.score.incorrect == 0
            assert await repo.record(owner, first.id, marks, "submit-a") == a

            second = await repo.start(owner, "start-2", setup)
            answer = {second.questions[0].id: second.questions[0].options[0].id}
            await repo.record(owner, second.id, MockAnswerCommand(revision=1, answers=answer))
            stamp += timedelta(minutes=5)
            sold = await repo.record(
                owner, second.id, MockAnswerCommand(revision=2, answers={}), "late"
            )
            assert sold.status == "expired" and sold.answers == answer
            assert sold.score.unanswered == 2 and sold.score.seconds_spent == 300
            assert sold == await repo.get(owner, second.id)
            assert not await repo.list(other)

    run_database_task(run(), postgres=business_db[0] == "postgres")
