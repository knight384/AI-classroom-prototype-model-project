"""Bounded, local-only admission checks with synthetic principals."""

import asyncio
import multiprocessing
from hashlib import sha256
from uuid import uuid4

import httpx
import pytest
from test_auth import ORIGIN
from test_auth import signer as signer
from test_persistence import business_db as business_db
from test_persistence import run_case

from classroom.admission import Admission, Budget, Lane, Refused, classify
from classroom.auth import SupabaseVerifier
from classroom.config import Settings
from classroom.db_runtime import run_database_task
from classroom.http.main import create_app
from classroom.job_contracts import JobError
from classroom.storage.catalog import CatalogRepository
from classroom.storage.contracts import StorageError
from classroom.storage.database import open_business_database
from classroom.storage.study import StudyRepository


def policy():
    return {lane: Budget(5, 2, 4, 2) for lane in Lane}


def test_boundaries_fairness_and_release():
    stamp = [10.0]
    gate = Admission(policy(), lambda: stamp[0])
    a, b = uuid4(), uuid4()
    with gate.reserve(Lane.UPLOAD, a), gate.reserve(Lane.UPLOAD, b):
        with pytest.raises(Refused) as denied:
            with gate.reserve(Lane.UPLOAD, uuid4()):
                pytest.fail()
        assert denied.value.retry is None
        with gate.reserve(Lane.EXAM, a):
            pass
    with pytest.raises(RuntimeError), gate.reserve(Lane.UPLOAD, a):
        raise RuntimeError()
    with pytest.raises(Refused) as denied, gate.reserve(Lane.UPLOAD, a):
        pytest.fail()
    assert denied.value.retry == 5
    with pytest.raises(asyncio.CancelledError), gate.reserve(Lane.UPLOAD, b):
        raise asyncio.CancelledError()
    assert not gate._active[Lane.UPLOAD]
    for _ in range(32):
        with pytest.raises(Refused), gate.reserve(Lane.UPLOAD, uuid4()):
            pytest.fail()
    assert len(gate._events[Lane.UPLOAD]) == 4
    stamp[0] = 9
    with pytest.raises(Refused), gate.reserve(Lane.UPLOAD, a):
        pytest.fail()
    stamp[0] = 15
    with gate.reserve(Lane.UPLOAD, a):
        assert gate._counts[Lane.UPLOAD] == {a: 1}


def test_route_classes():
    for path, ops in create_app().openapi()["paths"].items():
        if path.startswith("/v1/"):
            for method in ops:
                lane = classify(method.upper(), path)
                if method == "delete":
                    assert lane == Lane.WITHDRAW
                if "mock-exams" in path or path.endswith("/submission"):
                    assert lane == Lane.EXAM
                if method == "post" and path.endswith("-jobs"):
                    assert lane == Lane.GENERATE


def test_signed_pressure(business_db, signer, caplog):
    public, sign = signer
    a, b = uuid4(), uuid4()
    clock = [0.0]
    guard = Admission(policy(), lambda: clock[0])

    async def run():
        cfg = Settings(
            supabase_url=ORIGIN, database_url=business_db[1].render_as_string(hide_password=False)
        )
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(lambda _: httpx.Response(200, json={"keys": [public]}))
        ) as jwks:
            app = create_app(cfg, verifier=SupabaseVerifier(cfg, jwks), admission=guard)
            async with (
                app.router.lifespan_context(app),
                httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=app), base_url="http://test"
                ) as client,
            ):

                def headers(owner):
                    return {
                        "Authorization": "Bearer " + sign(sub=str(owner)),
                        "X-Forwarded-For": "synthetic-network",
                        "X-Learner": "private-marker",
                    }

                path = "/v1/study/documents"
                for n, status in enumerate([401, 401, 429]):
                    assert (
                        await client.get(path, headers={"Forwarded": f"invalid-{n}"})
                    ).status_code == status
                for owner, status in [(a, 200), (a, 200), (a, 429), (b, 200)]:
                    res = await client.get(
                        path, headers={**headers(owner), "X-Forwarded-For": str(uuid4())}
                    )
                    assert res.status_code == status
                    if status == 429:
                        assert res.headers["retry-after"] == "5"
                        assert res.json()["code"] == "rate_limited"
                        assert res.headers["cache-control"] == "private, no-store"
                assert (
                    await client.get("/v1/study/mock-exams/timing", headers=headers(a))
                ).status_code == 200
                assert (
                    await client.delete(path + "/" + str(uuid4()), headers=headers(a))
                ).status_code == 404
                clock[0] = float("nan")
                assert (
                    await client.post(
                        "/v1/lessons",
                        headers={**headers(a), "Idempotency-Key": "new"},
                        json={"topic_id": "ohms-law"},
                    )
                ).status_code == 503
                assert (await client.get("/health/live")).status_code == 200
                assert (
                    await client.get("/v1/study/mock-exams/timing", headers=headers(a))
                ).status_code == 200
                assert (
                    await client.get("/v1/study/mock-exams/timing", headers=headers(a))
                ).status_code == 429
                clock[0] = 5
                assert (await client.get(path, headers=headers(a))).status_code == 200
                assert (
                    "private-marker" not in caplog.text and "synthetic-network" not in caplog.text
                )
                assert "admission" in caplog.text and str(a) not in caplog.text

    caplog.set_level("INFO")
    run_case(business_db, run)


async def upload(sessions, owner, key, data):
    return await StudyRepository(sessions).accept(
        owner, "synthetic.txt", "text/plain", sha256(data).hexdigest(), data, key, 2
    )


def submit_process(url, owner, key, barrier, results):
    async def run():
        async with open_business_database(url) as sessions:
            sessions.configure(info={"study_queue_limit": 1})
            barrier.wait(timeout=30)
            try:
                await upload(sessions, owner, key, key.bytes)
            except JobError as exc:
                results.put((key, exc.code))
            else:
                results.put((key, "accepted"))

    run_database_task(run(), postgres=url.get_backend_name() == "postgresql")


def test_two_process_queue(business_db):
    owner, peer = uuid4(), uuid4()
    url = business_db[1]

    async def seed():
        async with open_business_database(url) as sessions:
            for learner in (owner, peer):
                await CatalogRepository(sessions).create_learner(learner)

    run_case(business_db, seed)
    ctx = multiprocessing.get_context("spawn")
    barrier, results = ctx.Barrier(2), ctx.Queue()
    workers = [
        ctx.Process(target=submit_process, args=(url, owner, uuid4(), barrier, results))
        for _ in range(2)
    ]
    try:
        for process in workers:
            process.start()
        for process in workers:
            process.join(45)
            assert process.exitcode == 0
        outcomes = {status: key for key, status in (results.get(timeout=2), results.get(timeout=2))}
        assert outcomes.keys() == {"accepted", "queue_full"}
    finally:
        for process in workers:
            if process.is_alive():
                process.terminate()
                process.join(5)
        results.close()

    async def reopen():
        async with open_business_database(url) as sessions:
            sessions.configure(info={"study_queue_limit": 1})
            repo = StudyRepository(sessions)
            key = outcomes["accepted"]
            docs = await repo.list_documents(owner)
            assert len(docs) == 1
            assert (await upload(sessions, owner, key, key.bytes)).id == docs[0].id
            with pytest.raises(StorageError):
                await upload(sessions, owner, key, b"different")
            await upload(sessions, peer, uuid4(), b"peer")
            await repo.delete(owner, docs[0].id)
            retry = outcomes["queue_full"]
            await upload(sessions, owner, retry, retry.bytes)
            assert len(await repo.list_documents(peer)) == 1

    run_case(business_db, reopen)


def test_synthetic_auth_pressure():
    """Offline account-surrogate experiment only. No requests to identity services."""
    from hashlib import blake2b
    from secrets import token_bytes
    from uuid import UUID

    secret = token_bytes(32)
    stamp = [0.0]
    guard = Admission(policy(), lambda: stamp[0])

    def decide(alias):
        surrogate = UUID(
            bytes=blake2b(alias.casefold().encode(), key=secret, digest_size=16).digest()
        )
        try:
            with guard.reserve(Lane.WRITE, surrogate):
                return "allow"
        except Refused as denial:
            return "wait" if denial.retry else "busy"

    assert [decide(name) for name in ("A", "a", "A", "B", "C", "D")] == [
        "allow",
        "allow",
        "wait",
        "allow",
        "allow",
        "busy",
    ]
    for i in range(64):
        assert decide(str(i)) == "busy"
    assert len(guard._counts[Lane.WRITE]) == 3
    stamp[0] = 5
    assert decide("A") == "allow"
