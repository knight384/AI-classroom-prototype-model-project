import asyncio
from contextlib import asynccontextmanager
from uuid import uuid4

import pytest
from sqlalchemy import update
from test_persistence import business_db as business_db
from test_persistence import run_case
from workflow_support import WorkflowProvider

from classroom.config import Settings
from classroom.job_contracts import JobKind, JobState
from classroom.note_contracts import LessonNoteSource, TopicNoteSource
from classroom.storage.card_generation import (
    CardGenerationRepository,
    CardGenerationRequest,
    GeneratedCards,
    SuggestedCard,
)
from classroom.storage.cards import CardContent, CardRepository
from classroom.storage.catalog import CatalogRepository
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.database import open_business_database
from classroom.storage.decks import DeckName, DeckRepository
from classroom.storage.jobs import JobRepository
from classroom.storage.memory import MemoryRepository
from classroom.storage.models import Job
from classroom.storage.repository import now
from classroom.worker import Worker


def test_flashcard_drafts_are_private_and_fenced(business_db):
    async def scenario():
        owner, other = uuid4(), uuid4()
        started, release = asyncio.Event(), asyncio.Event()
        evidence = 1
        content = CardContent(kind="formula", prompt="Ohm's law?", answer="V = I × R")

        class Provider(WorkflowProvider):
            async def generate_structured(self, request, response_model):
                assert response_model is GeneratedCards
                started.set()
                await release.wait()
                return self.response(
                    GeneratedCards(cards=(SuggestedCard(content=content, evidence=evidence),))
                )

        @asynccontextmanager
        async def provider():
            yield Provider()

        async def probe():
            pass

        async with open_business_database(business_db[1]) as sessions:
            for identifier in (owner, other):
                await CatalogRepository(sessions).create_learner(identifier)
            decks, cards = DeckRepository(sessions), CardRepository(sessions)
            repository, jobs = CardGenerationRepository(sessions), JobRepository(sessions)
            worker = Worker(jobs, None, Settings(), probe, provider)
            deck = await decks.create(owner, "study", DeckName(title="Physics"))
            topic = CardGenerationRequest(source=TopicNoteSource(kind="topic", topic="ohms-law"))
            with pytest.raises(StorageError) as foreign:
                await repository.accept(other, deck.id, "foreign", topic, 3)
            assert foreign.value.code == StorageCode.NOT_FOUND
            missing = CardGenerationRequest(source=LessonNoteSource(kind="lesson", lesson=uuid4()))
            with pytest.raises(StorageError):
                await repository.accept(owner, deck.id, "nonexistent", missing, 3)

            first, replay = await asyncio.gather(
                repository.accept(owner, deck.id, "one", topic, 3),
                repository.accept(owner, deck.id, "one", topic, 3),
            )
            assert first == replay
            with pytest.raises(StorageError):
                await repository.accept(owner, deck.id, "two", topic, 3)
            lease = await jobs.claim(worker.identity, 60, kind=JobKind.FLASHCARD)
            assert lease is not None
            task = asyncio.create_task(worker.execute(lease))
            try:
                await asyncio.wait_for(started.wait(), 15)
                async with sessions.begin() as session:
                    await session.execute(
                        update(Job).where(Job.id == first.id).values(lease_until=now())
                    )
                fresh = await jobs.claim("replacement", 60, kind=JobKind.FLASHCARD)
                assert fresh is not None and fresh.generation == 2
            finally:
                release.set()
                await task
            assert (await repository.list(owner, deck.id))[0].cards == ()
            await worker.execute(fresh)
            batch = (await repository.list(owner, deck.id))[0]
            assert batch.state == JobState.SUCCEEDED and batch.cards[0].state == "draft"
            assert await cards.list(owner, deck.id) == ()
            with pytest.raises(StorageError):
                await repository.decide(other, deck.id, first.id, 0, content)
            revised = content.model_copy(update={"answer": "Voltage = current × resistance"})
            accepted, repeated = await asyncio.gather(
                repository.decide(owner, deck.id, first.id, 0, revised),
                repository.decide(owner, deck.id, first.id, 0, revised),
            )
            assert accepted == repeated and (await cards.list(owner, deck.id)) == (accepted,)

            second = await repository.accept(owner, deck.id, "bad-citation", topic, 3)
            evidence = 3
            lease = await jobs.claim(worker.identity, 60, kind=JobKind.FLASHCARD)
            assert lease is not None
            await worker.execute(lease)
            assert (await jobs.status(owner, second.id)).failure == "invalid_tutor_evidence"

            started.clear()
            release.clear()
            evidence = 1
            pending = await repository.accept(owner, deck.id, "clear-during", topic, 3)
            lease = await jobs.claim(worker.identity, 60, kind=JobKind.FLASHCARD)
            assert lease is not None
            task = asyncio.create_task(worker.execute(lease))
            try:
                await asyncio.wait_for(started.wait(), 15)
                await MemoryRepository(sessions).advance_epoch(owner)
            finally:
                release.set()
                await task
            with pytest.raises(StorageError):
                await repository.decide(owner, deck.id, pending.id, 0, content)
            assert await cards.list(owner, deck.id) == (accepted,)

            pending = await repository.accept(owner, deck.id, "delete-during", topic, 3)
            await decks.delete(owner, deck.id)
            with pytest.raises(StorageError):
                await repository.accept(owner, deck.id, "delete-during", topic, 3)
            assert await jobs.claim(worker.identity, 60, kind=JobKind.FLASHCARD) is None

    run_case(business_db, scenario)
