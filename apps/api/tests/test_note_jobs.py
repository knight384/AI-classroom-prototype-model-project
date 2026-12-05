import asyncio
from contextlib import asynccontextmanager
from uuid import uuid4

import pytest
from langgraph.checkpoint.memory import InMemorySaver
from test_persistence import business_db as business_db
from test_persistence import run_case
from workflow_support import WorkflowProvider

from classroom.config import Settings
from classroom.job_contracts import JobKind, JobState
from classroom.note_contracts import GeneratedNote, NoteEdit, TopicNoteSource
from classroom.runtime import open_admitted_classroom
from classroom.storage.contracts import StorageError
from classroom.storage.database import open_business_database
from classroom.storage.jobs import JobRepository
from classroom.storage.note_jobs import NoteJobRepository
from classroom.storage.notes import NoteRepository
from classroom.worker import Worker


def test_note_command_replay_cancellation_and_revisions(business_db):
    async def scenario():
        owner, other = uuid4(), uuid4()
        started, release = asyncio.Event(), asyncio.Event()

        class Provider(WorkflowProvider):
            async def generate_structured(self, request, response_model):
                assert response_model is GeneratedNote
                started.set()
                await release.wait()
                return self.response(
                    GeneratedNote(
                        title="Current",
                        summary="Synthetic notes.",
                        definitions=("Current is charge flow.",),
                        formulas=("V = IR",),
                        examples=("A closed circuit.",),
                        mistakes=("Confusing units.",),
                        revision_questions=("What is current?",),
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
            commands = NoteJobRepository(sessions)
            notes = NoteRepository(sessions)
            jobs = JobRepository(sessions)
            worker = Worker(jobs, app, Settings(), probe, provider)
            source = TopicNoteSource(kind="topic", topic="ohms-law")
            receipt, duplicate = await asyncio.gather(
                commands.accept(owner, "generate", source, 2),
                commands.accept(owner, "generate", source, 2),
            )
            assert receipt == duplicate
            assert (await commands.pending(owner)) == (receipt,)
            with pytest.raises(StorageError):
                await commands.status(other, receipt.id)
            lease = await jobs.claim(worker.identity, 60, kind=JobKind.NOTE)
            assert lease is not None
            release.set()
            await worker.execute(lease)
            assert (await commands.status(owner, receipt.id)).state == JobState.SUCCEEDED
            edited = await notes.edit(
                owner, receipt.id, NoteEdit(revision=1, title="My note", learner_text="Own text")
            )
            assert edited.revision == 2
            with pytest.raises(StorageError):
                await commands.accept(owner, "capped", source, 2, max_receipts=1)

            assert (await commands.accept(owner, "generate", source, 2)).id == receipt.id
            assert (await notes.read(owner, receipt.id)).learner_text == "Own text"
            await notes.delete(owner, receipt.id)
            with pytest.raises(StorageError):
                await commands.accept(owner, "generate", source, 2)

            started.clear()
            release.clear()
            another = await commands.accept(owner, "cancel", source, 2)
            lease = await jobs.claim(worker.identity, 60, kind=JobKind.NOTE)
            assert lease is not None
            task = asyncio.create_task(worker.execute(lease))
            try:
                await asyncio.wait_for(started.wait(), 15)
                await commands.cancel(owner, another.id)
            finally:
                release.set()
                await task
            with pytest.raises(StorageError):
                await notes.read(owner, another.id)
            with pytest.raises(StorageError):
                await commands.accept(owner, "cancel", source, 2)

    run_case(business_db, scenario)
