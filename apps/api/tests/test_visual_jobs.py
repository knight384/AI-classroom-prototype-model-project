import asyncio
from contextlib import asynccontextmanager
from hashlib import sha256
from uuid import uuid4

import pytest
from pydantic import ValidationError
from sqlalchemy import update
from test_persistence import business_db as business_db
from test_persistence import run_case
from workflow_support import WorkflowProvider

from classroom.config import Settings
from classroom.job_contracts import JobKind, JobState
from classroom.note_contracts import DocumentNoteSource, LessonNoteSource
from classroom.storage.catalog import CatalogRepository
from classroom.storage.contracts import StorageError
from classroom.storage.database import open_business_database
from classroom.storage.jobs import JobRepository
from classroom.storage.models import Job
from classroom.storage.repository import now
from classroom.storage.study import StudyRepository
from classroom.storage.visuals import VisualRepository
from classroom.visual_contracts import Text, VisualStep
from classroom.visual_generation import GeneratedVisual
from classroom.worker import Worker


def test_visual_jobs_replay_and_fence(business_db):
    async def scenario():
        owner, other = uuid4(), uuid4()
        started, release = asyncio.Event(), asyncio.Event()
        citations = (1,)

        class Provider(WorkflowProvider):
            async def generate_structured(self, request, response_model):
                assert response_model is GeneratedVisual
                started.set()
                await release.wait()
                return self.response(
                    GeneratedVisual(
                        title="Voltage",
                        citations=citations,
                        steps=(
                            VisualStep(
                                title="Potential difference",
                                description="Review voltage.",
                                blocks=(Text(text="Voltage is potential difference."),),
                            ),
                        ),
                    )
                )

        @asynccontextmanager
        async def provider():
            yield Provider()

        async def probe():
            pass

        async with open_business_database(business_db[1]) as sessions:
            for identifier in (owner, other):
                await CatalogRepository(sessions).create_learner(identifier)
            visuals, documents, jobs = (
                VisualRepository(sessions),
                StudyRepository(sessions),
                JobRepository(sessions),
            )
            worker = Worker(jobs, None, Settings(), probe, provider)
            with pytest.raises(StorageError):
                await visuals.accept(
                    owner, "lesson", LessonNoteSource(kind="lesson", lesson=uuid4()), 3
                )
            body = b"Voltage measures potential difference."
            document = await documents.accept(
                owner,
                "voltage.txt",
                "text/plain",
                sha256(body).hexdigest(),
                body,
                uuid4(),
                3,
            )
            source = DocumentNoteSource(kind="documents", documents=(document.id,), focus="voltage")
            with pytest.raises(StorageError):
                await visuals.accept(owner, "before-ready", source, 3)
            extraction = await jobs.claim(worker.identity, 60, kind=JobKind.DOCUMENT)
            assert extraction is not None
            await worker.execute(extraction)
            with pytest.raises(StorageError):
                await visuals.accept(other, "foreign", source, 3)
            receipt, duplicate = await asyncio.gather(
                visuals.accept(owner, "first", source, 3), visuals.accept(owner, "first", source, 3)
            )
            assert receipt == duplicate
            assert (await visuals.pending(owner)) == (receipt,)
            lease = await jobs.claim(worker.identity, 60, kind=JobKind.VISUAL)
            assert lease is not None
            task = asyncio.create_task(worker.execute(lease))
            try:
                await asyncio.wait_for(started.wait(), 15)
                async with sessions.begin() as session:
                    await session.execute(
                        update(Job).where(Job.id == receipt.id).values(lease_until=now())
                    )
                replacement = await jobs.claim("replacement", 60, kind=JobKind.VISUAL)
                assert replacement is not None and replacement.generation == 2
            finally:
                release.set()
                await task
            assert (await visuals.status(owner, receipt.id)).state == JobState.RUNNING
            await worker.execute(replacement)
            assert (await visuals.status(owner, receipt.id)).state == JobState.SUCCEEDED
            assert (await visuals.read(owner, receipt.id)).citations[0].document_id == document.id

            citations = (999,)
            rejected = await visuals.accept(owner, "unverified", source, 3)
            unverified = await jobs.claim(worker.identity, 60, kind=JobKind.VISUAL)
            assert unverified is not None
            await worker.execute(unverified)
            assert (await visuals.status(owner, rejected.id)).state == JobState.FAILED
            with pytest.raises(StorageError):
                await visuals.read(owner, rejected.id)

            citations = (1,)
            started.clear()
            release.clear()
            pending = await visuals.accept(owner, "second", source, 3)
            lease = await jobs.claim(worker.identity, 60, kind=JobKind.VISUAL)
            assert lease is not None
            task = asyncio.create_task(worker.execute(lease))
            try:
                await asyncio.wait_for(started.wait(), 15)
                await documents.delete(owner, document.id)
            finally:
                release.set()
                await task
            assert await visuals.list(owner) == ()
            for identifier in (pending.id, receipt.id):
                with pytest.raises(StorageError):
                    await visuals.status(owner, identifier)
            with pytest.raises(StorageError):
                await visuals.accept(owner, "second", source, 3)

    run_case(business_db, scenario)


def test_generated_visual_rejects_executable_blocks():
    with pytest.raises(ValidationError):
        GeneratedVisual.model_validate(
            {
                "title": "Ohm's law",
                "steps": [
                    {
                        "title": "Resistance",
                        "description": "Understand resistance.",
                        "blocks": [{"kind": "script", "source": "console.log('unsafe')"}],
                    }
                ],
            }
        )
