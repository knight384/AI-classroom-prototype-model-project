"""Server-clock, ownership and replay tests for persisted mock exams."""

import asyncio
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from uuid import uuid4

import pytest
from pydantic import TypeAdapter, ValidationError
from test_persistence import business_db as business_db

from classroom.db_runtime import run_database_task
from classroom.storage import mock_exams
from classroom.storage.catalog import CatalogRepository
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.database import open_business_database
from classroom.storage.mock_exams import (
    AdjustedExamSetup,
    ExamSetup,
    MockAnswerCommand,
    MockAttempt,
    MockExamRepository,
    MockExamSetup,
    StandardExamSetup,
    TimingPolicy,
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


def test_timing_contract():
    adapter = TypeAdapter(ExamSetup)
    base = dict(topics=["ohms-law"], questions=2, difficulty="mixed")
    for minutes in (5, 15, 90):
        assert adapter.validate_python(dict(base, minutes=minutes)).minutes == minutes
    for patch in [
        {"minutes": 91},
        {"minutes": 4},
        {"minutes": True},
        {"minutes": "15"},
        {"minutes": 15, "deadline": "2099-01-01"},
        {"minutes": 30, "mode": "practice"},
        {"minutes": 150, "mode": "adjusted"},
        {"minutes": 150, "policy_version": 1},
        {"minutes": 150, "mode": "adjusted", "policy_version": True},
        {"minutes": 150, "mode": "adjusted", "policy_version": 1, "owner": "foreign"},
    ]:
        with pytest.raises(ValidationError):
            adapter.validate_python({**base, **patch})
    assert TimingPolicy(version=2, default_minutes=20).adjusted_max_minutes == 200


def test_adjusted_replay_expiry_and_grading(business_db, monkeypatch):
    stamp = datetime(2027, 1, 1, tzinfo=UTC)
    monkeypatch.setattr(mock_exams, "now", lambda: stamp)
    owner, other = uuid4(), uuid4()
    base = dict(topics=("ohms-law",), questions=2, difficulty="mixed")
    adjusted = AdjustedExamSetup(**base, minutes=150, mode="adjusted", policy_version=1)

    async def run():
        nonlocal stamp
        async with open_business_database(business_db[1]) as sessions:
            for account in (owner, other):
                await CatalogRepository(sessions).provision_learner(account)
            repo = MockExamRepository(sessions)
            legacy = MockExamSetup(**base, minutes=15)
            original = await repo.start(owner, "legacy", legacy)
            expected = b'{"topics":["ohms-law"],"difficulty":"mixed","questions":2,"minutes":15}'
            async with sessions() as session:
                old = await session.get(MockAttempt, original.id)
                assert old.digest == sha256(expected).hexdigest()
                fixed = items(old)
            monkeypatch.setattr(mock_exams, "make_items", lambda *_: fixed)
            answers = {fixed[0].id: fixed[0].correct}
            body = MockAnswerCommand(revision=1, answers=answers)
            standard = await repo.record(owner, original.id, body, "standard")
            assert await repo.start(owner, "legacy", legacy) == standard
            for minutes in [5, 15, 90, 149]:
                attempt = await repo.start(
                    owner, str(minutes), adjusted.model_copy(update={"minutes": minutes})
                )
                assert attempt.seconds_remaining == 60 * minutes
                await repo.record(owner, attempt.id, body, "finish")
            with pytest.raises(StorageError) as invalid:
                await repo.start(owner, "too-long", adjusted.model_copy(update={"minutes": 151}))
            assert invalid.value.code == StorageCode.INVALID_INPUT
            first, again = await asyncio.gather(
                *(repo.start(owner, "adjust", adjusted) for _ in range(2))
            )
            assert first == again and first.seconds_remaining == 9000 and first.score is None
            assert first.deadline - first.started_at == timedelta(minutes=150)
            assert "correct" not in first.model_dump_json()
            with pytest.raises(StorageError):
                await repo.record(other, first.id, body, "foreign")
            with pytest.raises(StorageError):
                await repo.start(owner, "adjust", legacy)
            saved = await repo.record(owner, first.id, body)
            with pytest.raises(StorageError):
                await repo.record(owner, first.id, body)
            submit = body.model_copy(update={"revision": saved.revision})
            a, b = await asyncio.gather(
                *(repo.record(owner, first.id, submit, "done") for _ in range(2))
            )
            assert a == b and a.score == standard.score
            with pytest.raises(StorageError):
                await repo.record(
                    owner, first.id, MockAnswerCommand(revision=2, answers={}), "done"
                )
            edge = await repo.start(owner, "edge", adjusted)
            monkeypatch.setattr(
                mock_exams, "TIMING_POLICY", TimingPolicy(version=2, default_minutes=10)
            )
            assert await repo.start(owner, "edge", adjusted) == edge
            stamp = edge.deadline - timedelta(microseconds=1)
            saved = await repo.record(owner, edge.id, body)
            assert saved.status == "active" and saved.seconds_remaining == 1
            stamp = edge.deadline
            expired = await repo.record(
                owner, edge.id, MockAnswerCommand(revision=2, answers={}), "late"
            )
            assert expired.status == "expired" and expired.answers == answers
            assert expired.score.seconds_spent == 9000
            with pytest.raises(StorageError) as stale:
                await repo.start(owner, "stale", adjusted)
            assert stale.value.code == StorageCode.CONFLICT
            monkeypatch.setattr(
                mock_exams, "TIMING_POLICY", TimingPolicy(version=3, default_minutes=20)
            )
            extended = await repo.start(
                owner, "extended", adjusted.model_copy(update={"minutes": 200, "policy_version": 3})
            )
            assert extended.seconds_remaining == 12000
            assert (await repo.list(owner))[0].setup == extended.setup

    run_database_task(run(), postgres=business_db[0] == "postgres")


def test_adjusted_restart(business_db):
    # A fresh interpreter must recover the exact acknowledged attempt.
    owner = uuid4()

    async def seed():
        async with open_business_database(business_db[1]) as sessions:
            await CatalogRepository(sessions).provision_learner(owner)
            return await MockExamRepository(sessions).start(
                owner,
                "restart",
                AdjustedExamSetup(
                    topics=("ohms-law",),
                    questions=2,
                    difficulty="mixed",
                    minutes=150,
                    mode="adjusted",
                    policy_version=1,
                ),
            )

    attempt = run_database_task(seed(), postgres=business_db[0] == "postgres")
    script = """
import os,sys
from uuid import UUID
from sqlalchemy.engine import make_url
from classroom.storage.database import open_business_database
from classroom.storage.mock_exams import MockExamRepository, MockExamView
from classroom.db_runtime import run_database_task
url=make_url(os.environ["DATABASE_URL"])
expected=MockExamView.model_validate_json(sys.stdin.buffer.read())
async def check():
    async with open_business_database(url) as sessions:
        repo=MockExamRepository(sessions)
        actual=await repo.start(UUID(sys.argv[1]),"restart",expected.setup)
        assert 0<actual.seconds_remaining<=expected.seconds_remaining
        assert actual.model_copy(update={"seconds_remaining":expected.seconds_remaining})==expected
run_database_task(check(),postgres=url.get_backend_name()=="postgresql")
"""
    subprocess.run(
        [sys.executable, "-c", script, str(owner)],
        input=attempt.model_dump_json().encode(),
        check=True,
        timeout=45,
    )


def test_compatible_reader_after_policy_rollback(business_db, monkeypatch):
    """Rehearse a policy rollback while keeping readers for both tagged formats."""
    owner = uuid4()
    base = dict(topics=("ohms-law",), questions=2, difficulty="mixed")
    legacy = MockExamSetup(**base, minutes=15)
    standard = StandardExamSetup(**base, minutes=90, mode="standard", policy_version=2)
    adjusted = AdjustedExamSetup(**base, minutes=200, mode="adjusted", policy_version=2)

    async def run():
        async with open_business_database(business_db[1]) as sessions:
            await CatalogRepository(sessions).provision_learner(owner)
            repo = MockExamRepository(sessions)
            original = await repo.start(owner, "legacy", legacy)
            empty = MockAnswerCommand(revision=1, answers={})
            sealed = await repo.record(owner, original.id, empty, "seal")
            initial = mock_exams.TIMING_POLICY
            upgrade = TimingPolicy(version=2, default_minutes=20)
            monkeypatch.setattr(mock_exams, "TIMING_POLICY", upgrade)
            normal = await repo.start(owner, "standard", standard)
            receipt = await repo.record(owner, normal.id, empty, "submit")
            active = await repo.start(owner, "adjusted", adjusted)

            # Test only the legacy parser against copies. Never boot an old server.
            async with sessions() as session:
                for attempt in (normal, active):
                    stored = await session.get(MockAttempt, attempt.id)
                    with pytest.raises(ValidationError):
                        MockExamSetup.model_validate(dict(stored.setup))

        monkeypatch.setattr(mock_exams, "TIMING_POLICY", initial)
        async with open_business_database(business_db[1]) as sessions:
            repo = MockExamRepository(sessions)
            assert await repo.start(owner, "legacy", legacy) == sealed
            assert await repo.record(owner, normal.id, empty, "submit") == receipt
            restored = await repo.start(owner, "adjusted", adjusted)
            assert restored.id == active.id and restored.deadline == active.deadline
            assert restored.setup == adjusted and restored.score is None
            assert {row.id for row in await repo.list(owner)} == {original.id, normal.id, active.id}
            await repo.record(owner, active.id, empty, "finish")
            for setup in (standard, adjusted):
                with pytest.raises(StorageError) as stale:
                    await repo.start(owner, "new", setup)
                assert stale.value.code == StorageCode.CONFLICT
            assert len(await repo.list(owner)) == 3

    run_database_task(run(), postgres=business_db[0] == "postgres")
