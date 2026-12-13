"""Opt-in synthetic cold recovery. Never consumes an existing database URL."""

import hashlib
import io
import os
import secrets
import shutil
import socket
import sqlite3
import subprocess
import sys
import tarfile
import tempfile
from contextlib import closing, contextmanager
from datetime import timedelta
from pathlib import Path
from time import perf_counter
from uuid import uuid4

import httpx
import pytest
from alembic import command
from alembic.config import Config
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from sqlalchemy import func, select, update
from test_persistence import INI, run_case
from workflow_support import WorkflowProvider, answers_for

from classroom.auth import Principal
from classroom.config import Settings
from classroom.http.main import create_app
from classroom.job_contracts import JobError, JobKind, JobState
from classroom.runtime import open_admitted_classroom
from classroom.storage.commands import ClassroomCommands
from classroom.storage.database import open_business_database
from classroom.storage.jobs import JobRepository
from classroom.storage.memory import MemoryRepository
from classroom.storage.models import Job
from classroom.storage.repository import now
from classroom.storage.study import StudyRepository
from classroom.storage.study_originals import StudyOriginal
from classroom.worker import Worker
from classroom.workflow.checkpoints import (
    initialize_postgres_checkpoints,
    open_postgres_checkpoints,
    open_sqlite_checkpoints,
)


@contextmanager
def cluster(folder, port, fresh, password):
    root = Path(os.environ["DR_PG_BIN"]).resolve(strict=True)
    if fresh:
        with tempfile.TemporaryDirectory(dir=folder.parent) as temp:
            pw = Path(temp) / "init"
            pw.write_text(password + "\n", encoding="ascii")
            subprocess.run(
                [
                    root / "initdb",
                    "-D",
                    folder,
                    "-U",
                    "classroom",
                    "-A",
                    "scram-sha-256",
                    f"--pwfile={pw}",
                    "-E",
                    "UTF8",
                    "--locale=C",
                ],
                check=True,
                timeout=90,
            )
    ctl = [root / "pg_ctl", "-D", folder, "-w"]
    subprocess.run(
        [*ctl, "-l", folder.with_suffix(".log"), "-o", f"-h 127.0.0.1 -p {port}", "start"],
        check=True,
    )
    try:
        yield
    finally:
        subprocess.run([*ctl, "-m", "fast", "stop"], check=True)


def snapshot(source, target, pg):
    start = perf_counter()
    if pg:
        assert not (source / "postmaster.pid").exists()
        shutil.copytree(source, target)
        for path in source.rglob("*"):
            if path.is_file():
                assert path.read_bytes() == (target / path.relative_to(source)).read_bytes()
    else:
        target.mkdir()
        for name in ("business", "graph"):
            with (
                closing(sqlite3.connect(source / name)) as src,
                closing(sqlite3.connect(target / name)) as dst,
            ):
                src.backup(dst)
                assert dst.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
                assert not dst.execute("PRAGMA foreign_key_check").fetchall()
    print(target.name, round(perf_counter() - start, 3))


def seal(folder, archive, key, context):
    # Small, locally generated cold fixtures only. No external archive input.
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
        tar.add(folder, arcname="snapshot")
    nonce = os.urandom(12)
    with archive.open("xb") as output:
        output.write(nonce + AESGCM(key).encrypt(nonce, buffer.getvalue(), context))


def unseal(blob, target, key, context):
    data = AESGCM(key).decrypt(blob[:12], blob[12:], context)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        if any(not (member.isfile() or member.isdir()) for member in tar):
            raise ValueError("unexpected archive entry")
        target.mkdir()
        tar.extractall(target, filter="data")
    return target / "snapshot"


def require_withdrawals(records, expected):
    if records != [expected]:
        raise RuntimeError("withdrawal reconciliation incomplete")


@pytest.mark.parametrize("kind", ["sqlite", "postgres"])
def test_recovery(kind, tmp_path, monkeypatch, quiz_payload):
    from contextlib import nullcontext

    pg = kind == "postgres"
    owner, other = uuid4(), uuid4()
    principal = Principal(owner)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    password = secrets.token_hex(24)
    dsn = f"postgresql://classroom:{password}@127.0.0.1:{port}/postgres"
    provider = WorkflowProvider(quiz_payload)
    original = tmp_path / "original"
    backup = tmp_path / "backup"
    restored = tmp_path / "restored"

    withdrawals = []

    async def withdraw(url, doc):
        async with open_business_database(url) as sessions:
            repo = StudyRepository(sessions)
            await repo.delete(owner, doc.id)
            assert not await repo.list_documents(owner)
            withdrawals.append((owner, doc.id))

    async def signals(url, expected_ready, expected_queue):
        api = create_app(
            Settings(
                database_url=url,
                supabase_url="https://test.invalid",
                classroom_signing_key=secrets.token_hex(32),
            )
        )
        async with (
            api.router.lifespan_context(api),
            httpx.AsyncClient(
                transport=httpx.ASGITransport(app=api), base_url="http://test"
            ) as client,
        ):
            for route, status in (
                ("live", 200),
                ("ready", expected_ready),
                ("queue", expected_queue),
            ):
                result = await client.get("/health/" + route)
                assert result.status_code == status
                assert str(owner) not in result.text

    async def exercise(folder, url, previous):
        if pg and not previous:
            await initialize_postgres_checkpoints(dsn)
        store = open_postgres_checkpoints(dsn) if pg else open_sqlite_checkpoints(folder / "graph")
        async with (
            store as saver,
            open_business_database(url) as sessions,
            open_admitted_classroom(url, saver, provider) as (app, probe),
        ):
            jobs = JobRepository(sessions)
            commands = ClassroomCommands(sessions)
            docs = StudyRepository(sessions)
            memory = MemoryRepository(sessions)
            worker = Worker(jobs, app, Settings(), probe)
            if not previous:
                await app.bootstrap_synthetic(owner)
                await app.bootstrap_synthetic(other)
                await memory.advance_epoch(owner)
                data = b"Current and voltage."
                doc = await docs.accept(
                    owner,
                    "lesson.txt",
                    "text/plain",
                    hashlib.sha256(data).hexdigest(),
                    data,
                    uuid4(),
                    3,
                )
                await worker.execute(await jobs.claim(worker.identity, 60))
                assert (await docs.page(owner, doc.id, 1)).text == data.decode()
                prep = await commands.prepare(principal, "ohms-law", "start")
                await worker.execute(await jobs.claim(worker.identity, 60))
                lesson = await app.get_lesson(owner, prep.lesson_id)
                answers = answers_for(lesson)
                receipt = await commands.submit(principal, prep.lesson_id, answers, "grade")
                stale = await jobs.claim(worker.identity, 60)
                pending = await commands.prepare(Principal(other), "electric-power", "pending")
                return doc, receipt, answers, stale, pending
            doc, receipt, answers, stale, pending = previous
            assert await memory.get_epoch(owner) == 1
            assert await memory.get_epoch(other) == 0
            assert not await docs.list_documents(other)
            assert (await docs.page(owner, doc.id, 1)).text == "Current and voltage."
            require_withdrawals(withdrawals, (owner, doc.id))
            await docs.delete(*withdrawals[0])
            assert not await docs.list_documents(owner)
            async with sessions.begin() as session:
                assert await session.scalar(select(func.count()).select_from(StudyOriginal)) == 0
                await session.execute(
                    update(Job)
                    .where(Job.id == stale.job_id)
                    .values(lease_until=now() - timedelta(seconds=1))
                )
            await signals(url, 200, 503)
            with pytest.raises(JobError, match="not_found"):
                await jobs.status(other, receipt.job_id)
            assert (await jobs.status(other, pending.job_id)).state == JobState.QUEUED
            assert (await jobs.status(owner, receipt.job_id)).state == JobState.RUNNING
            assert await commands.submit(principal, receipt.lesson_id, answers, "grade") == receipt
            assert (await app.assessment_availability(owner, receipt.lesson_id)).correct_count == 3
            lease = await jobs.claim(worker.identity, 60, kind=JobKind.RESUME)
            assert lease.generation > stale.generation
            with pytest.raises(JobError, match="lease_lost"):
                await jobs.finish(stale, JobState.SUCCEEDED)
            await worker.execute(lease)
            assert (await app.get_result(owner, receipt.lesson_id)).score.correct_count == 3
            await worker.execute(await jobs.claim(worker.identity, 60))
            assert (await jobs.status(other, pending.job_id)).state == JobState.SUCCEEDED
            await signals(url, 200, 200)

    def run(folder, previous=None):
        if not pg:
            folder.mkdir(exist_ok=True)
        url = (
            dsn.replace("postgresql:", "postgresql+psycopg:")
            if pg
            else f"sqlite+aiosqlite:///{folder.as_posix()}/business"
        )
        monkeypatch.setenv("DATABASE_URL", url)
        with cluster(folder, port, not previous, password) if pg else nullcontext():
            config = Config(str(INI))
            if not previous:
                # Last reviewed Phase 3 schema, before the separate graph tables exist.
                command.upgrade(config, "0023_mock_exam_attempts")
            command.upgrade(config, "head")
            if not previous:
                command.check(config)
            if folder == original and previous:
                return run_case((kind, url), lambda: withdraw(url, previous[0]))
            result = run_case((kind, url), lambda: exercise(folder, url, previous))
            if os.getenv("DR_ROLLBACK") == "1":
                root = tmp_path / "previous"
                if not root.exists():
                    tree = subprocess.check_output(
                        [
                            "git",
                            "-C",
                            Path(__file__).resolve().parents[3],
                            "archive",
                            "43fc16942bc45093214b39a317cc48b799974d80:apps/api",
                            "classroom",
                        ]
                    )
                    with tarfile.open(fileobj=io.BytesIO(tree)) as tar:
                        tar.extractall(root, filter="data")
                receipt = (previous or result)[1]
                subprocess.run(
                    [
                        sys.executable,
                        Path(__file__).with_name("rollback_readback.py").resolve(),
                        str(owner),
                        str(receipt.lesson_id),
                        str(other),
                        folder / "graph",
                        "completed" if previous else "accepted",
                    ],
                    cwd=root,
                    env={
                        **os.environ,
                        "PYTHONPATH": str(root),
                        "DR_SIGNING": secrets.token_hex(32),
                    },
                    check=True,
                    timeout=90,
                )
            return result

    previous = run(original)
    if pg:
        run_case((kind, dsn), lambda: signals(os.environ["DATABASE_URL"], 503, 503))
    snapshot_at = perf_counter()
    key = AESGCM.generate_key(bit_length=256)
    context = f"disposable:{kind}:{uuid4()}".encode()
    archive = tmp_path / "cold.aead"
    with tempfile.TemporaryDirectory(dir=tmp_path) as scratch:
        stage = Path(scratch) / "snapshot"
        snapshot(original, stage, pg)
        seal(stage, archive, key, context)
    blob = archive.read_bytes()
    print(kind, "bytes", len(blob), "sealed", round(perf_counter() - snapshot_at, 3))
    denied = tmp_path / "denied"
    for bad, secret, aad in [
        (blob[:-1] + bytes([blob[-1] ^ 1]), key, context),
        (blob[:-8], key, context),
        (blob, os.urandom(32), context),
        (blob, key, b"other"),
    ]:
        with pytest.raises(InvalidTag):
            unseal(bad, denied, secret, aad)
        assert not denied.exists()
    with pytest.raises(RuntimeError, match="reconciliation incomplete"):
        require_withdrawals(withdrawals, (owner, previous[0].id))
    run(original, previous)
    start = perf_counter()
    print("age", round(start - snapshot_at, 3))
    folder = unseal(archive.read_bytes(), backup, key, context)
    snapshot(folder, restored, pg)
    run(restored, previous)
    print("validated", round(perf_counter() - start, 3))
