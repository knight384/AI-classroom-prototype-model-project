import asyncio
import json
import os
import subprocess
import sys
from contextlib import suppress
from datetime import timedelta
from uuid import uuid4

import pytest
from langgraph.checkpoint.memory import InMemorySaver
from sqlalchemy import func, select, text, update
from test_persistence import business_db as business_db
from test_persistence import run_case
from workflow_support import WorkflowProvider, answers_for

from classroom.application import ApplicationError
from classroom.auth import Principal
from classroom.config import Settings
from classroom.job_contracts import JobError, JobKind, JobState
from classroom.providers.contracts import Outcome, ProviderError
from classroom.runtime import _WORKER_LOCK, _admit_worker, open_admitted_classroom
from classroom.storage.commands import ClassroomCommands
from classroom.storage.contracts import StorageError
from classroom.storage.database import open_business_database
from classroom.storage.fencing import active_lease
from classroom.storage.jobs import JobRepository
from classroom.storage.memory import MemoryRepository
from classroom.storage.models import IdempotencyRecord, Job, Learner, Submission
from classroom.storage.repository import now
from classroom.worker import Worker
from classroom.workflow.engine import _thread_config


def test_atomic_commands_replay_and_checkpoint_failure(business_db, quiz_payload, caplog):
    async def run():
        owner, stranger = uuid4(), uuid4()
        principal = Principal(owner)
        provider = WorkflowProvider(quiz_payload)
        saver = InMemorySaver()
        async with (
            open_business_database(business_db[1]) as sessions,
            open_admitted_classroom(business_db[1], saver, provider) as (app, probe),
        ):
            await app.bootstrap_synthetic(owner)
            await app.bootstrap_synthetic(stranger)
            jobs = JobRepository(sessions)
            commands = ClassroomCommands(sessions)
            worker = Worker(jobs, app, Settings(), probe)
            receipts = await asyncio.gather(
                *(commands.prepare(principal, "ohms-law", "start-1") for _ in range(4))
            )
            prep = receipts[0]
            assert all(receipt == prep for receipt in receipts)
            with pytest.raises(JobError, match="conflict"):
                await commands.prepare(principal, "electric-power", "start-1")
            with pytest.raises(JobError, match="not_found"):
                await jobs.status(stranger, prep.job_id)
            lease = await jobs.claim(worker.identity, 60)
            assert lease.job_id == prep.job_id
            # Crash boundary after publication, before recording job completion.
            await worker._perform(lease)
            calls = provider.calls.copy()
            await worker.execute(lease)
            assert calls == provider.calls
            lesson = await app.get_lesson(owner, prep.lesson_id)
            answers = answers_for(lesson)
            with pytest.raises(StorageError, match="not_found"):
                await commands.submit(Principal(stranger), prep.lesson_id, answers, "foreign")
            # A failing INSERT must roll the accepted score and receipt back as well.
            from sqlalchemy import event

            async with sessions() as session:
                engine = session.bind.sync_engine

            def fail_job(_conn, _cursor, sql, *_):
                if sql.lstrip().startswith("INSERT INTO jobs"):
                    raise RuntimeError("Synthetic scheduling fault")

            event.listen(engine, "before_cursor_execute", fail_job)
            try:
                with pytest.raises(RuntimeError, match="Synthetic scheduling fault"):
                    await commands.submit(principal, prep.lesson_id, answers, "score-1")
            finally:
                event.remove(engine, "before_cursor_execute", fail_job)
            async with sessions() as session:
                assert await session.scalar(select(func.count()).select_from(Submission)) == 0
            resume = await commands.submit(principal, prep.lesson_id, answers, "score-1")
            assert resume == await commands.submit(
                principal, prep.lesson_id, tuple(reversed(answers)), "score-2"
            )
            with pytest.raises(StorageError, match="conflict"):
                await commands.submit(
                    principal, prep.lesson_id, answers_for(lesson, "DDD"), "score-3"
                )
            availability = await app.assessment_availability(owner, lesson.lesson_id)
            assert (availability.state, availability.correct_count) == ("accepted", 3)
            await saver.adelete_thread(
                _thread_config(lesson.lesson_id)["configurable"]["thread_id"]
            )
            await worker.execute(await jobs.claim(worker.identity, 60))
            status = await jobs.status(owner, resume.job_id)
            assert status.state == JobState.RECOVERY_REQUIRED
            assert status.failure == "recovery_required"
            assert (await app.assessment_availability(owner, lesson.lesson_id)).correct_count == 3
            async with sessions() as session:
                assert await session.scalar(select(func.count()).select_from(Job)) == 2
                assert (
                    await session.scalar(select(func.count()).select_from(IdempotencyRecord)) == 3
                )
            assert "score-1" not in caplog.text and str(owner) not in caplog.text

    run_case(business_db, run)


def test_concurrent_claim_expiration_and_fenced_business_write(business_db, quiz_payload):
    async def run():
        owner = uuid4()
        async with (
            open_business_database(business_db[1]) as sessions,
            open_admitted_classroom(
                business_db[1], InMemorySaver(), WorkflowProvider(quiz_payload)
            ) as (app, probe),
        ):
            await app.bootstrap_synthetic(owner)
            jobs = JobRepository(sessions)
            receipt = await ClassroomCommands(sessions).prepare(Principal(owner), "ohms-law", "one")
            claims = await asyncio.gather(*(jobs.claim(f"worker-{i}", 60) for i in range(6)))
            (first,) = [lease for lease in claims if lease is not None]
            assert first.job_id == receipt.job_id
            await jobs.renew(first, 60)
            async with sessions.begin() as session:
                await session.execute(update(Job).values(lease_until=now() - timedelta(seconds=1)))
            second = await jobs.claim(first.worker_id, 60)
            assert second.generation == first.generation + 1
            with pytest.raises(JobError, match="lease_lost"):
                await jobs.renew(first, 60)
            with pytest.raises(JobError, match="lease_lost"):
                await jobs.finish(first, JobState.SUCCEEDED)
            token = active_lease.set(first)
            try:
                with pytest.raises(JobError, match="lease_lost"):
                    await MemoryRepository(sessions).advance_epoch(owner)
            finally:
                active_lease.reset(token)
            assert await MemoryRepository(sessions).get_epoch(owner) == 0
            await jobs.finish(second, JobState.QUEUED, "storage_unavailable", delay=30)
            assert await jobs.claim("another", 60) is None
            with pytest.raises(ApplicationError, match="worker_busy"):
                async with _admit_worker(business_db[1]):
                    pytest.fail("Second graph worker admitted")
            await probe()

    run_case(business_db, run)


def test_clear_and_inactive_jobs_do_not_invoke_provider(business_db, quiz_payload):
    async def run():
        owner = uuid4()
        provider = WorkflowProvider(quiz_payload, reject_calls=True)

        class BrokenDeletion(InMemorySaver):
            async def adelete_thread(self, thread_id):
                if self.fail:
                    raise OSError("external detailed error")
                await super().adelete_thread(thread_id)

        saver = BrokenDeletion()
        saver.fail = True
        async with (
            open_business_database(business_db[1]) as sessions,
            open_admitted_classroom(business_db[1], saver, provider) as (app, probe),
        ):
            await app.bootstrap_synthetic(owner)
            queue = JobRepository(sessions)
            worker = Worker(queue, app, Settings(), probe)
            commands = ClassroomCommands(sessions)
            principal = Principal(owner)
            start = await commands.prepare(principal, "ohms-law", "start")
            clear = await commands.clear_memory(principal, "erase")
            assert await commands.clear_memory(principal, "erase") == clear
            assert await MemoryRepository(sessions).get_epoch(owner) == 1
            inactive = await commands.prepare(principal, "ohms-law", "inactive")
            await worker.execute(await queue.claim(worker.identity, 60))
            assert (await queue.status(owner, start.job_id)).failure == "stale_epoch"
            async with sessions.begin() as session:
                await session.execute(update(Learner).values(account_status="inactive"))
            await worker.execute(await queue.claim(worker.identity, 60))
            assert (await queue.status(owner, clear.job_id)).failure == "cleanup_pending"
            await worker.execute(await queue.claim(worker.identity, 60))
            assert (await queue.status(owner, inactive.job_id)).failure == "inactive_account"
            saver.fail = False
            async with sessions.begin() as session:
                await session.execute(
                    update(Job).where(Job.id == clear.job_id).values(scheduled_at=now())
                )
            await worker.execute(await queue.claim(worker.identity, 60))
            assert (await queue.status(owner, clear.job_id)).state == JobState.SUCCEEDED
            with pytest.raises(JobError, match="inactive_account"):
                await commands.prepare(principal, "ohms-law", "blocked")

    run_case(business_db, run)


@pytest.mark.parametrize(
    "failure", [Outcome.NETWORK, Outcome.AUTHENTICATION, Outcome.TIMEOUT, Outcome.RATE_LIMIT]
)
def test_worker_retry_policy_and_exhaustion(business_db, quiz_payload, failure):
    async def run():
        owner = uuid4()

        class FailingProvider(WorkflowProvider):
            async def generate_text(self, request):
                self.record("teach", request)
                raise ProviderError(failure)

        provider = FailingProvider(quiz_payload)
        async with (
            open_business_database(business_db[1]) as sessions,
            open_admitted_classroom(business_db[1], InMemorySaver(), provider) as (app, probe),
        ):
            await app.bootstrap_synthetic(owner)
            settings = Settings(worker_max_attempts=2, worker_retry_base_seconds=0.2)
            commands = ClassroomCommands(sessions, settings)
            receipt = await commands.prepare(Principal(owner), "ohms-law", "retry")
            queue = JobRepository(sessions)
            worker = Worker(queue, app, settings, probe)
            await worker.execute(await queue.claim(worker.identity, 60))
            job = await queue.status(owner, receipt.job_id)
            if failure == Outcome.AUTHENTICATION:
                assert job.state == JobState.FAILED and job.failure == "authentication"
                assert provider.calls == ["teach"]
                return
            assert job.failure == failure.value and job.state == JobState.QUEUED
            assert job.scheduled_at > now() - timedelta(seconds=1)
            async with sessions.begin() as session:
                await session.execute(update(Job).values(scheduled_at=now()))
            await worker.execute(await queue.claim(worker.identity, 60))
            job = await queue.status(owner, receipt.job_id)
            assert job.state == JobState.FAILED and job.failure == "attempts_exhausted"
            assert provider.calls == ["teach", "teach"]

    run_case(business_db, run)


_CLAIM = """
import json, os
from classroom.db_runtime import run_database_task
from classroom.storage.database import open_business_database
from classroom.storage.jobs import JobRepository
async def main():
    async with open_business_database(os.environ["DATABASE_URL"]) as sessions:
        job = await JobRepository(sessions).claim(os.environ["SYNTHETIC_WORKER"], 60)
        print(json.dumps(None if job is None else [str(job.job_id), job.generation]))
run_database_task(main(), postgres=os.environ["DATABASE_URL"].startswith("postgresql"))
"""


def test_competing_processes_and_restart_after_claim(business_db, quiz_payload):
    async def run():
        owner = uuid4()
        async with (
            open_business_database(business_db[1]) as sessions,
            open_admitted_classroom(
                business_db[1], InMemorySaver(), WorkflowProvider(quiz_payload)
            ) as (app, probe),
        ):
            await app.bootstrap_synthetic(owner)
            receipt = await ClassroomCommands(sessions).prepare(
                Principal(owner), "ohms-law", "spawn"
            )

            async def child(label):
                env = dict(os.environ, SYNTHETIC_WORKER=label)
                process = await asyncio.to_thread(
                    subprocess.run,
                    [sys.executable, "-c", _CLAIM],
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=45,
                )
                assert process.returncode == 0, process.stderr
                return json.loads(process.stdout)

            results = await asyncio.gather(child("first-process"), child("second-process"))
            assert [result for result in results if result] == [[str(receipt.job_id), 1]]
            async with sessions.begin() as session:
                await session.execute(update(Job).values(lease_until=now() - timedelta(seconds=1)))
            jobs = JobRepository(sessions)
            worker = Worker(jobs, app, Settings(), probe)
            lease = await jobs.claim(worker.identity, 60)
            assert lease.generation == 2
            await worker.execute(lease)
            assert (await jobs.status(owner, receipt.job_id)).state == JobState.SUCCEEDED

    run_case(business_db, run)


_EXTRACT_AND_EXIT = """
import os
from classroom.db_runtime import run_database_task
from classroom.document_processing import extract_document
from classroom.storage.database import open_business_database
from classroom.storage.fencing import active_lease
from classroom.storage.jobs import JobRepository
from classroom.storage.study import StudyRepository

async def main():
    async with open_business_database(os.environ["DATABASE_URL"]) as sessions:
        lease = await JobRepository(sessions).claim("interrupted-document-worker", 90)
        assert lease is not None
        active_lease.set(lease)
        _, media, original = await StudyRepository(sessions).begin_processing(lease)
        assert len(await extract_document(media, original)) == 2
        os._exit(73)

run_database_task(main(), postgres=os.environ["DATABASE_URL"].startswith("postgresql"))
"""


def test_document_worker_process_exit_after_extraction(business_db, quiz_payload):
    from hashlib import sha256

    from test_study_documents import synthetic_pdf

    from classroom.storage.study import StudyRepository

    async def run():
        owner = uuid4()
        data = synthetic_pdf()
        async with (
            open_business_database(business_db[1]) as sessions,
            open_admitted_classroom(
                business_db[1], InMemorySaver(), WorkflowProvider(quiz_payload)
            ) as (app, probe),
        ):
            await app.bootstrap_synthetic(owner)
            repo = StudyRepository(sessions)
            accepted = await repo.accept(
                owner,
                "circuits.pdf",
                "application/pdf",
                sha256(data).hexdigest(),
                data,
                uuid4(),
                3,
            )
            assert accepted.status == "queued"
            ended = await asyncio.to_thread(
                subprocess.run,
                [sys.executable, "-c", _EXTRACT_AND_EXIT],
                capture_output=True,
                text=True,
                timeout=60,
            )
            assert ended.returncode == 73, ended.stderr
            assert (await repo.list_documents(owner))[0].status == "processing"
            async with sessions.begin() as transaction:
                await transaction.execute(
                    update(Job).where(Job.operation_id == accepted.id).values(lease_until=now())
                )
            jobs = JobRepository(sessions)
            classroom = await ClassroomCommands(sessions).prepare(
                Principal(owner), "ohms-law", "untouched-by-document-worker"
            )
            worker = Worker(jobs, None, Settings(), probe)
            lease = await jobs.claim(worker.identity, 60, kind=JobKind.DOCUMENT)
            assert lease is not None and lease.generation == 2
            await worker.execute(lease)
            assert (await jobs.status(owner, lease.job_id)).state == JobState.SUCCEEDED
            assert (await jobs.status(owner, classroom.job_id)).state == JobState.QUEUED
            assert (await repo.page(owner, accepted.id, 2)).text == (
                "Voltage measures potential difference."
            )
            assert await jobs.claim(worker.identity, 60, kind=JobKind.DOCUMENT) is None

    run_case(business_db, run)


@pytest.mark.postgres
@pytest.mark.parametrize("business_db", ["postgres"], indirect=True)
def test_admission_detects_postgres_connection_loss(business_db):
    async def run():
        async with _admit_worker(business_db[1]) as probe:
            await probe()
            async with open_business_database(business_db[1]) as sessions:
                async with sessions.begin() as session:
                    query = text(
                        "SELECT pg_terminate_backend(pid) FROM pg_locks WHERE locktype = 'advisory'"
                        " AND classid = 0 AND objid = :key AND granted"
                    )
                    assert (await session.execute(query, {"key": _WORKER_LOCK})).scalar_one()
            with pytest.raises(ApplicationError, match="worker_lock_lost"):
                await probe()

    run_case(business_db, run)


def test_shutdown_cancels_job_and_leaves_lease_for_recovery(business_db, quiz_payload):
    async def run():
        started, cancelled, stop = asyncio.Event(), asyncio.Event(), asyncio.Event()
        owner = uuid4()

        class DelayedProvider(WorkflowProvider):
            async def generate_text(self, request):
                started.set()
                try:
                    await asyncio.Event().wait()
                finally:
                    cancelled.set()

        async with (
            open_business_database(business_db[1]) as sessions,
            open_admitted_classroom(
                business_db[1],
                InMemorySaver(),
                DelayedProvider(quiz_payload),
            ) as (app, probe),
        ):
            await app.bootstrap_synthetic(owner)
            receipt = await ClassroomCommands(sessions).prepare(
                Principal(owner), "ohms-law", "wait"
            )
            jobs = JobRepository(sessions)
            worker = Worker(jobs, app, Settings(worker_shutdown_seconds=0.1), probe)
            task = asyncio.create_task(worker.run(stop))
            try:
                await asyncio.wait_for(started.wait(), 5)
                stop.set()
                await asyncio.wait_for(task, 5)
            finally:
                if not task.done():
                    task.cancel()
                    with suppress(asyncio.CancelledError):
                        await task
            assert cancelled.is_set()
            assert (await jobs.status(owner, receipt.job_id)).state == JobState.RUNNING

    run_case(business_db, run)


def test_last_attempt_recovers_already_committed_resume(business_db, quiz_payload):
    async def run():
        owner = uuid4()
        provider = WorkflowProvider(quiz_payload)
        async with (
            open_business_database(business_db[1]) as sessions,
            open_admitted_classroom(
                business_db[1],
                InMemorySaver(),
                provider,
            ) as (app, probe),
        ):
            await app.bootstrap_synthetic(owner)
            settings = Settings(worker_max_attempts=1, worker_owner_queue_limit=1)
            commands = ClassroomCommands(sessions, settings)
            principal = Principal(owner)
            jobs = JobRepository(sessions)
            worker = Worker(jobs, app, settings, probe)
            prep = await commands.prepare(principal, "ohms-law", "first")
            with pytest.raises(JobError, match="queue_full"):
                await commands.clear_memory(principal, "full")
            assert await MemoryRepository(sessions).get_epoch(owner) == 0
            await worker.execute(await jobs.claim(worker.identity, 60))
            lesson = await app.get_lesson(owner, prep.lesson_id)
            receipt = await commands.submit(principal, prep.lesson_id, answers_for(lesson), "grade")
            lease = await jobs.claim(worker.identity, 60)
            await worker._perform(lease)
            assert (await app.get_result(owner, prep.lesson_id)).score.correct_count == 3
            calls = provider.calls.copy()
            async with sessions.begin() as session:
                await session.execute(
                    update(Job)
                    .where(Job.id == receipt.job_id)
                    .values(lease_until=now() - timedelta(seconds=1))
                )
            assert await jobs.claim("replacement", 60) is None
            assert (await jobs.status(owner, receipt.job_id)).state == JobState.SUCCEEDED
            assert calls == provider.calls

    run_case(business_db, run)
