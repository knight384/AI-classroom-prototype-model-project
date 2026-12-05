import asyncio
import json
import subprocess
import sys
from contextlib import asynccontextmanager
from hashlib import sha256
from uuid import uuid4

import pytest
from langgraph.checkpoint.memory import InMemorySaver
from sqlalchemy import update
from test_persistence import business_db as business_db
from test_persistence import run_case
from workflow_support import WorkflowProvider

from classroom.config import Settings
from classroom.job_contracts import JobKind, JobState
from classroom.runtime import open_admitted_classroom
from classroom.storage.contracts import StorageError
from classroom.storage.database import open_business_database
from classroom.storage.jobs import JobRepository
from classroom.storage.models import Job
from classroom.storage.repository import now
from classroom.storage.study import StudyRepository
from classroom.storage.tutor_jobs import TutorJobRepository
from classroom.tutor import TutorService
from classroom.tutor_contracts import GeneratedAnswer, TutorQuestion
from classroom.worker import Worker


def test_tutor_commands_recover_and_invalidate(business_db):
    async def scenario():
        owner, other = uuid4(), uuid4()
        launched, release = asyncio.Event(), asyncio.Event()

        class Provider(WorkflowProvider):
            async def generate_structured(self, request, response_model):
                assert response_model is GeneratedAnswer
                launched.set()
                await release.wait()
                return self.response(
                    GeneratedAnswer(
                        answer="Synthetic circuit explanation.",
                        citations=(1,) if json.loads(request.prompt)["excerpts"] else (),
                    )
                )

        @asynccontextmanager
        async def provider():
            yield Provider()

        async with (
            open_business_database(business_db[1]) as sessions,
            open_admitted_classroom(business_db[1], InMemorySaver(), Provider()) as (app, probe),
        ):
            for learner in (owner, other):
                await app.bootstrap_synthetic(learner)
            commands, jobs, tutor = (
                TutorJobRepository(sessions),
                JobRepository(sessions),
                TutorService(sessions),
            )
            conversation = await tutor.create(owner, "Circuits")
            question = TutorQuestion(question="How does a circuit work?")
            first, replay = await asyncio.gather(
                commands.accept(owner, conversation.id, "same-command", question, 3),
                commands.accept(owner, conversation.id, "same-command", question, 3),
            )
            assert first == replay
            assert (await commands.pending(owner, conversation.id)) == (first,)
            with pytest.raises(StorageError):
                await commands.status(other, conversation.id, first.id)
            worker = Worker(jobs, app, Settings(), probe, provider)
            lease = await jobs.claim(worker.identity, 60, kind=JobKind.TUTOR)
            assert lease is not None
            task = asyncio.create_task(worker.execute(lease))
            try:
                await asyncio.wait_for(launched.wait(), 15)
                async with sessions.begin() as session:
                    await session.execute(
                        update(Job).where(Job.id == first.id).values(lease_until=now())
                    )
                replacement = await jobs.claim("replacement", 60, kind=JobKind.TUTOR)
                assert replacement is not None and replacement.generation == lease.generation + 1
            finally:
                release.set()
                await task
            await worker.execute(replacement)
            assert (
                await commands.status(owner, conversation.id, first.id)
            ).state == JobState.SUCCEEDED
            transcript, _ = await tutor.snapshot(owner, conversation.id)
            assert len(transcript.turns) == 1
            replay_limited = await commands.accept(
                owner,
                conversation.id,
                "same-command",
                question,
                3,
                max_receipts=1,
            )
            assert replay_limited.id == first.id
            with pytest.raises(StorageError):
                await commands.accept(owner, conversation.id, "capped", question, 3, max_receipts=1)

            launched.clear()
            release.clear()
            next_turn = await commands.accept(owner, conversation.id, "second", question, 3)
            lease = await jobs.claim(worker.identity, 60, kind=JobKind.TUTOR)
            assert lease is not None
            pending = asyncio.create_task(worker.execute(lease))
            try:
                await asyncio.wait_for(launched.wait(), 15)
                await tutor.delete(owner, conversation.id)
            finally:
                release.set()
                await pending
            with pytest.raises(StorageError):
                await commands.status(owner, conversation.id, next_turn.id)
            with pytest.raises(StorageError):
                await commands.accept(owner, conversation.id, "second", question, 3)

            documents = StudyRepository(sessions)
            source_text = b"Voltage measures potential difference."
            document = await documents.accept(
                owner,
                "voltage.txt",
                "text/plain",
                sha256(source_text).hexdigest(),
                source_text,
                uuid4(),
                3,
            )
            source_question = TutorQuestion(question="What is voltage?", documents=(document.id,))
            second = await tutor.create(owner, "Sources")
            with pytest.raises(StorageError):
                await commands.accept(owner, second.id, "pre-ready", source_question, 3)
            extraction = await jobs.claim(worker.identity, 60, kind=JobKind.DOCUMENT)
            assert extraction is not None
            await worker.execute(extraction)
            launched.clear()
            release.clear()
            source_receipt = await commands.accept(owner, second.id, "source", source_question, 3)
            active = await jobs.claim(worker.identity, 60, kind=JobKind.TUTOR)
            assert active is not None
            pending = asyncio.create_task(worker.execute(active))
            try:
                await asyncio.wait_for(launched.wait(), 15)
                await documents.delete(owner, document.id)
            finally:
                release.set()
                await pending
            with pytest.raises(StorageError):
                await commands.status(owner, second.id, source_receipt.id)
            with pytest.raises(StorageError):
                await commands.accept(owner, second.id, "source", source_question, 3)
            assert (await tutor.snapshot(owner, second.id))[0].turns == ()

    run_case(business_db, scenario)


_TUTOR_CLAIM_AND_EXIT = """
import os
from classroom.db_runtime import run_database_task
from classroom.storage.database import open_business_database
from classroom.storage.fencing import active_lease
from classroom.storage.jobs import JobRepository
from classroom.storage.tutor_jobs import TutorJobRepository
from classroom.job_contracts import JobKind

async def run():
    async with open_business_database(os.environ["DATABASE_URL"]) as sessions:
        lease = await JobRepository(sessions).claim("interrupted-tutor", 60, kind=JobKind.TUTOR)
        assert lease is not None
        active_lease.set(lease)
        await TutorJobRepository(sessions).work(lease)
        os._exit(75)

run_database_task(run(), postgres=os.environ["DATABASE_URL"].startswith("postgresql"))
"""


def test_tutor_turn_recovers_after_process_exit(business_db):
    async def scenario():
        owner = uuid4()

        class Provider(WorkflowProvider):
            async def generate_structured(self, request, response_model):
                return self.response(GeneratedAnswer(answer="Recovered tutor answer."))

        @asynccontextmanager
        async def provider():
            yield Provider()

        async with (
            open_business_database(business_db[1]) as sessions,
            open_admitted_classroom(business_db[1], InMemorySaver(), Provider()) as (app, probe),
        ):
            await app.bootstrap_synthetic(owner)
            tutor = TutorService(sessions)
            conversation = await tutor.create(owner, "Restart")
            commands = TutorJobRepository(sessions)
            receipt = await commands.accept(
                owner,
                conversation.id,
                "interrupted",
                TutorQuestion(question="What is voltage?"),
                3,
            )
            exited = await asyncio.to_thread(
                subprocess.run,
                [sys.executable, "-c", _TUTOR_CLAIM_AND_EXIT],
                capture_output=True,
                text=True,
                timeout=60,
            )
            assert exited.returncode == 75, exited.stderr
            assert (
                await commands.status(owner, conversation.id, receipt.id)
            ).state == JobState.RUNNING
            async with sessions.begin() as session:
                await session.execute(
                    update(Job).where(Job.id == receipt.id).values(lease_until=now())
                )
            jobs = JobRepository(sessions)
            worker = Worker(jobs, app, Settings(), probe, provider)
            lease = await jobs.claim(worker.identity, 60, kind=JobKind.TUTOR)
            assert lease is not None and lease.generation == 2
            await worker.execute(lease)
            assert (
                await commands.status(owner, conversation.id, receipt.id)
            ).state == JobState.SUCCEEDED
            assert len((await tutor.snapshot(owner, conversation.id))[0].turns) == 1

    run_case(business_db, scenario)
