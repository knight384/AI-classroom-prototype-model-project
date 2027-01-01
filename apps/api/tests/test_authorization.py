"""Contract-wide identity checks and two-engine ownership regressions."""

import asyncio
import re
from dataclasses import replace
from datetime import timedelta
from time import time
from uuid import uuid4

import httpx
import pytest
from sqlalchemy import update
from test_auth import ORIGIN
from test_auth import signer as signer
from test_persistence import business_db as business_db
from test_persistence import run_case

from classroom.auth import SupabaseVerifier
from classroom.config import Settings
from classroom.http.main import create_app
from classroom.job_contracts import JobError, JobKind, JobState
from classroom.storage.catalog import CatalogRepository
from classroom.storage.database import open_business_database
from classroom.storage.fencing import active_lease
from classroom.storage.jobs import JobRepository
from classroom.storage.memory import MemoryRepository
from classroom.storage.models import Learner
from classroom.storage.repository import now
from classroom.storage.study import StudyRepository
from classroom.storage.tutor import TutorRepository
from classroom.worker import Worker


def test_private_operations(business_db, signer):
    public, sign = signer
    owner, other, inactive = uuid4(), uuid4(), uuid4()

    async def run():
        url = business_db[1]
        settings = Settings(
            supabase_url=ORIGIN, database_url=url.render_as_string(hide_password=False)
        )
        async with (
            open_business_database(url) as sessions,
            httpx.AsyncClient(
                transport=httpx.MockTransport(
                    lambda _: httpx.Response(200, json={"keys": [public]})
                )
            ) as jwks,
        ):
            for subject in (owner, other, inactive):
                await CatalogRepository(sessions).create_learner(subject)
            async with sessions.begin() as db:
                await db.execute(
                    update(Learner).where(Learner.id == inactive).values(account_status="inactive")
                )
            app = create_app(settings, verifier=SupabaseVerifier(settings, jwks))
            async with (
                app.router.lifespan_context(app),
                httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=app), base_url="http://test"
                ) as client,
            ):
                credentials = [
                    (None, 401),
                    ("invalid", 401),
                    (sign(exp=int(time()) - 600), 401),
                    (
                        sign(
                            sub=str(owner), amr=[{"method": "recovery", "timestamp": int(time())}]
                        ),
                        401,
                    ),
                    (sign(sub=str(inactive), exp=int(time()) + 600), 403),
                ]
                count = 0
                for path, operations in app.openapi()["paths"].items():
                    if not path.startswith("/v1/"):
                        continue
                    for method, op in operations.items():
                        assert op["security"]
                        count += 1
                        target = re.sub(
                            r"{(\w+)}",
                            lambda m: {"index": "0", "number": "1", "topic_id": "ohms-law"}.get(
                                m[1], str(uuid4())
                            ),
                            path,
                        )
                        for token, status in credentials:
                            headers = {"Authorization": "Bearer " + token} if token else {}
                            response = await client.request(method, target, headers=headers)
                            assert response.status_code == status, (
                                method,
                                path,
                                status,
                                response.status_code,
                            )
                            assert response.headers["cache-control"] == "private, no-store"
                assert count == 75
                sessions_by_owner = [
                    {
                        "Authorization": "Bearer " + sign(sub=str(subject)),
                        "Idempotency-Key": "same-command",
                    }
                    for subject in (owner, other)
                ]
                for family in ("decks", "conversations"):
                    base = "/v1/study/" + family
                    ids = []
                    for i, headers in enumerate(sessions_by_owner):
                        body = {"title": f"Private marker {i} ' % _"}
                        result = await client.post(base, json=body, headers=headers)
                        assert result.is_success, (family, result.status_code)
                        ids.append(result.json()["id"])
                        assert "owner_id" not in result.json()
                        for field in (
                            "owner_id",
                            "account_status",
                            "grade",
                            "deadline",
                            "lease_owner",
                            "memory_epoch",
                            "state",
                        ):
                            invalid = await client.post(
                                base, json={**body, field: str(other)}, headers=headers
                            )
                            assert invalid.status_code == 422
                    assert ids[0] != ids[1]
                    for i, headers in enumerate(sessions_by_owner):
                        rows = await client.get(
                            base, params={"owner_id": str(other)}, headers=headers
                        )
                        assert (
                            rows.is_success and ids[i] in rows.text and ids[1 - i] not in rows.text
                        )
                        for method, suffix, body in [
                            ("DELETE", "", None),
                            ("POST", "/title", {"title": "Different"}),
                        ]:
                            for identifier in (ids[1 - i], uuid4()):
                                denied = await client.request(
                                    method,
                                    f"{base}/{identifier}{suffix}",
                                    headers=headers,
                                    json=body,
                                )
                                assert denied.status_code == 404, (
                                    family,
                                    method,
                                    denied.status_code,
                                )
                                assert "Private marker" not in denied.text

    run_case(business_db, run)


def test_lease_binding_and_inactive_writes(business_db):
    async def run():
        owner = uuid4()
        async with open_business_database(business_db[1]) as sessions:
            await CatalogRepository(sessions).create_learner(owner)
            docs = StudyRepository(sessions)
            jobs = JobRepository(sessions)
            item = await docs.accept(
                owner, "test.txt", "text/plain", "a" * 64, b"synthetic", uuid4(), 2
            )
            lease = await jobs.claim("worker", 60)
            assert lease
            for wrong in (
                replace(lease, kind=JobKind.NOTE),
                replace(lease, lesson_id=uuid4()),
                replace(lease, generation=lease.generation + 1),
                replace(lease, owner_id=uuid4()),
            ):
                with pytest.raises(JobError, match="lease_lost"):
                    await jobs.renew(wrong, 60)
                with pytest.raises(JobError, match="lease_lost"):
                    await jobs.finish(wrong, JobState.FAILED)
            token = active_lease.set(lease)
            try:
                await docs.begin_processing(lease)
                async with sessions.begin() as db:
                    await db.execute(
                        update(Learner).where(Learner.id == owner).values(account_status="inactive")
                    )
                with pytest.raises(JobError, match="inactive_account"):
                    await docs.publish(lease, item.id, ["private"])
            finally:
                active_lease.reset(token)
            with pytest.raises(JobError, match="inactive_account"):
                await MemoryRepository(sessions).advance_epoch(owner)
            assert await docs.expire(now() + timedelta(days=1)) == 1
            assert await docs.expire(now() + timedelta(days=1)) == 0

    run_case(business_db, run)


def test_busy_worker_sweeps(monkeypatch):
    """Advance the sweep clock while the first accepted job remains in flight."""
    from unittest.mock import AsyncMock, Mock

    async def run():
        stop = asyncio.Event()
        jobs = Mock()
        jobs.claim = AsyncMock(return_value=object())
        clock = iter([0, 0, 61, 61, 122, 122])
        monkeypatch.setattr("classroom.worker.perf_counter", lambda: next(clock))
        calls = 0

        async def probe():
            nonlocal calls
            calls += 1
            if calls == 3:
                stop.set()

        config = Settings(worker_concurrency=1, study_document_retention_days=1)
        worker = Worker(jobs, None, config, probe)

        async def hold(_):
            await stop.wait()

        worker.execute = hold
        worker.study.expire = AsyncMock(return_value=0)
        await worker.run(stop)
        assert worker.study.expire.await_count >= 2

    asyncio.run(run())


def test_retention_batch_rechecks_and_restarts(business_db):
    async def run():
        owner = uuid4()
        async with open_business_database(business_db[1]) as sessions:
            await CatalogRepository(sessions).create_learner(owner)
            repo = TutorRepository(sessions)
            old = await repo.create(owner, "Synthetic private thread")
            from classroom.storage.study_retention import StudyRetention
            from classroom.storage.tutor import TutorConversation

            async with sessions.begin() as db:
                await db.execute(
                    update(TutorConversation)
                    .where(TutorConversation.id == old.id)
                    .values(updated_at=now() - timedelta(days=3))
                )
            recent = await repo.create(owner, "Independent fresh thread")
            for _ in range(2):
                await StudyRetention(sessions).expire(Settings(study_conversation_retention_days=1))
            async with sessions() as db:
                assert await db.get(TutorConversation, old.id) is None
                assert await db.get(TutorConversation, recent.id) is not None

    run_case(business_db, run)


def test_two_owners_sources_and_nested_cards(business_db):
    from hashlib import sha256

    from sqlalchemy import text

    from classroom.storage.cards import CardChange, CardContent, CardRepository
    from classroom.storage.contracts import StorageCode, StorageError
    from classroom.storage.decks import DeckName, DeckRepository
    from classroom.study_retrieval import retrieve

    async def run():
        async with open_business_database(business_db[1]) as sessions:
            owners = [uuid4(), uuid4()]
            docs = StudyRepository(sessions)
            jobs = JobRepository(sessions)
            decks = DeckRepository(sessions)
            cards = CardRepository(sessions)
            items = []
            for i, owner in enumerate(owners):
                await CatalogRepository(sessions).create_learner(owner)
                content = CardContent(kind="formula", prompt="Voltage", answer=f"marker{i}")
                deck = await decks.create(owner, "deck", DeckName(title=f"Study {i}"))
                card = await cards.create(owner, deck.id, "card", content)
                marker = f"voltage marker{i}"
                item = await docs.accept(
                    owner,
                    "lecture.txt",
                    "text/plain",
                    sha256(marker.encode()).hexdigest(),
                    marker.encode(),
                    uuid4(),
                    2,
                )
                lease = await jobs.claim("worker", 60)
                assert lease and lease.owner_id == owner
                token = active_lease.set(lease)
                try:
                    await docs.begin_processing(lease)
                    await docs.publish(lease, item.id, [marker])
                finally:
                    active_lease.reset(token)
                items.append((deck.id, card.id, item.id))
            for i, owner in enumerate(owners):
                deck, card, doc = items[i]
                other_deck, other_card, foreign = items[1 - i]
                assert (await docs.page(owner, doc, 1)).text == f"voltage marker{i}"
                assert (await cards.list(owner, deck))[0].id == card
                for parent, child in [
                    (deck, other_card),
                    (other_deck, card),
                    (other_deck, other_card),
                ]:
                    with pytest.raises(StorageError) as denial:
                        await cards.edit(
                            owner, parent, child, CardChange(revision=1, content=content)
                        )
                    assert denial.value.code == StorageCode.NOT_FOUND
                async with sessions() as db:
                    if business_db[0] == "sqlite":
                        assert await db.scalar(text("PRAGMA foreign_keys")) == 1
                    with pytest.raises(StorageError):
                        await docs.originals.read(db, owner, foreign)
                with pytest.raises(StorageError):
                    await docs.page(owner, foreign, 1)
                with pytest.raises(StorageError):
                    await docs.delete(owner, foreign)
                found = await retrieve(docs, owner, (doc, foreign), "voltage")
                assert [row.text for row in found] == [f"voltage marker{i}"]
            for owner, (_, _, doc) in zip(owners, items, strict=True):
                await docs.delete(owner, doc)
                assert not await retrieve(docs, owner, (doc,), "voltage")

    run_case(business_db, run)


def test_quarantined_restore_reconciles_withdrawal(business_db, tmp_path):
    import sqlite3

    from classroom.storage.contracts import StorageError

    # PostgreSQL exercises the quarantine logic only, without restoring a server.
    async def run():
        owner = uuid4()
        url = business_db[1]
        async with open_business_database(url) as sessions:
            await CatalogRepository(sessions).create_learner(owner)
            repo = StudyRepository(sessions)
            item = await repo.accept(
                owner, "fixture.txt", "text/plain", "f" * 64, b"private fixture", uuid4(), 2
            )
        restore_url = url
        if business_db[0] == "sqlite":
            from contextlib import closing

            restore_url = url.set(database=(tmp_path / "sealed.sqlite").as_posix())
            with (
                closing(sqlite3.connect(url.database)) as src,
                closing(sqlite3.connect(restore_url.database)) as dst,
            ):
                src.backup(dst)
            async with open_business_database(url) as sessions:
                await StudyRepository(sessions).delete(owner, item.id)
        async with open_business_database(restore_url) as sessions:
            repo = StudyRepository(sessions)
            # Simulate an independently held obligation while ingress is closed.
            assert (await repo.list_documents(owner))[0].id == item.id
            async with sessions.begin() as db:
                await db.execute(
                    update(Learner).where(Learner.id == owner).values(account_status="inactive")
                )
            await repo.delete(owner, item.id, expired_before=now() + timedelta(seconds=1))
            assert not await repo.list_documents(owner)
            async with sessions() as db:
                with pytest.raises(StorageError):
                    await repo.originals.read(db, owner, item.id)
            assert await JobRepository(sessions).claim("worker", 60) is None

    run_case(business_db, run)


def test_concurrent_graph_contexts(business_db, quiz_payload):
    from langgraph.checkpoint.memory import InMemorySaver
    from workflow_support import WorkflowProvider, answers_for

    from classroom.runtime import open_classroom_application

    async def run():
        from contextvars import ContextVar

        label = ContextVar("synthetic_owner")
        seen = set()

        class TaggedProvider(WorkflowProvider):
            async def generate_text(self, request):
                await super().generate_text(request)
                return self.response(
                    f"Current flows through a closed circuit. Example {label.get()}."
                )

            def record(self, operation, request):
                super().record(operation, request)
                foreign = "BetaMarker" if label.get() == "AlphaMarker" else "AlphaMarker"
                assert foreign not in request.prompt
                if label.get() in request.prompt:
                    seen.add(label.get())

        provider = TaggedProvider(quiz_payload)
        async with open_classroom_application(business_db[1], InMemorySaver(), provider) as app:

            async def exercise(name, owner):
                label.set(name)
                lesson = await app.start_lesson(owner, "ohms-law")
                assert name in lesson.model_dump_json()
                assert "answer_key" not in lesson.model_dump_json()
                answers = answers_for(lesson, "DDD")
                result = await app.submit_answers(owner, lesson.lesson_id, answers)
                assert await app.get_result(owner, lesson.lesson_id) == result
                return lesson.lesson_id

            a, b = uuid4(), uuid4()
            await app.bootstrap_synthetic(a)
            await app.bootstrap_synthetic(b)
            first, second = await asyncio.gather(
                exercise("AlphaMarker", a), exercise("BetaMarker", b)
            )
            assert seen == {"AlphaMarker", "BetaMarker"}
            assert first != second
            assert [row.lesson_id for row in await app.history(a)] == [first]
            assert [row.lesson_id for row in await app.history(b)] == [second]

    run_case(business_db, run)


def test_retention_partial_failure_and_batch(business_db, monkeypatch):
    from sqlalchemy import func, select

    from classroom.storage.contracts import StorageCode, StorageError
    from classroom.storage.study_retention import StudyRetention
    from classroom.storage.tutor import TutorConversation

    async def run():
        async with open_business_database(business_db[1]) as sessions:
            owners = [uuid4(), uuid4()]
            for owner in owners:
                await CatalogRepository(sessions).create_learner(owner)
            oldest = uuid4()
            async with sessions.begin() as db:
                for n in range(22):
                    db.add(
                        TutorConversation(
                            id=oldest if n == 0 else uuid4(),
                            owner_id=owners[n % 2],
                            title="Synthetic",
                            turns=[],
                            updated_at=now() - timedelta(days=30 - n),
                        )
                    )
            original = TutorRepository.delete
            calls = 0

            async def interrupt(self, *args, **kwargs):
                nonlocal calls
                calls += 1
                if calls == 2:
                    raise StorageError(StorageCode.UNAVAILABLE)
                await original(self, *args, **kwargs)

            config = Settings(study_conversation_retention_days=1)
            with monkeypatch.context() as patch:
                patch.setattr(TutorRepository, "delete", interrupt)
                with pytest.raises(StorageError):
                    await StudyRetention(sessions).expire(config)
            for expected in (21, 1, 0, 0):
                async with sessions() as db:
                    assert await db.get(TutorConversation, oldest) is None
                    assert (
                        await db.scalar(select(func.count()).select_from(TutorConversation))
                        == expected
                    )
                await StudyRetention(sessions).expire(config)

    run_case(business_db, run)
