from datetime import timedelta
from uuid import uuid4

import pytest
from sqlalchemy import update
from test_persistence import business_db as business_db
from test_persistence import run_case

from classroom.config import Settings
from classroom.job_contracts import JobState
from classroom.note_contracts import TopicNoteSource
from classroom.storage.catalog import CatalogRepository
from classroom.storage.contracts import StorageError
from classroom.storage.database import open_business_database
from classroom.storage.models import Job
from classroom.storage.note_jobs import NoteJobRepository
from classroom.storage.notes import NoteRepository, StudyNote
from classroom.storage.repository import now
from classroom.storage.study_retention import StudyRetention
from classroom.storage.tutor import TutorConversation, TutorRepository
from classroom.storage.tutor_jobs import TutorJobRepository
from classroom.tutor_contracts import TutorQuestion


def test_opt_in_study_retention(business_db):
    async def scenario():
        owner = uuid4()
        async with open_business_database(business_db[1]) as sessions:
            await CatalogRepository(sessions).create_learner(owner)
            tutor, notes = TutorRepository(sessions), NoteRepository(sessions)
            tutor_jobs, note_jobs = TutorJobRepository(sessions), NoteJobRepository(sessions)
            expiry = StudyRetention(sessions)
            old = now() - timedelta(days=3)
            stale = await tutor.create(owner, "Old discussion")
            fresh = await tutor.create(owner, "New discussion")
            question = TutorQuestion(question="What is voltage?")
            note_source = TopicNoteSource(kind="topic", topic="ohms-law")
            pending = await tutor_jobs.accept(owner, fresh.id, "expired-turn", question, 2)
            pending_note = await note_jobs.accept(owner, "expired-note", note_source, 2)
            note_id = uuid4()
            async with sessions.begin() as session:
                await session.execute(
                    update(TutorConversation)
                    .where(TutorConversation.id == stale.id)
                    .values(updated_at=old)
                )
                await session.execute(
                    update(Job)
                    .where(
                        Job.id.in_((pending.id, pending_note.id)),
                    )
                    .values(created_at=old)
                )
                session.add(
                    StudyNote(
                        id=note_id,
                        owner_id=owner,
                        command="old-draft",
                        source={"fingerprint": "synthetic"},
                        title="Old note",
                        learner_text="My private note.",
                        generated=None,
                        sources=[],
                        revision=1,
                        deleted=False,
                        updated_at=old,
                    )
                )
            await expiry.expire(Settings())
            assert (await tutor_jobs.status(owner, fresh.id, pending.id)).state == JobState.QUEUED
            assert (await notes.read(owner, note_id)).learner_text
            await expiry.expire(
                Settings(
                    study_conversation_retention_days=1,
                    study_note_retention_days=1,
                    study_pending_generation_retention_hours=1,
                )
            )
            assert [item.id for item in await tutor.list_conversations(owner)] == [fresh.id]
            with pytest.raises(StorageError):
                await notes.read(owner, note_id)
            with pytest.raises(StorageError):
                await tutor_jobs.accept(owner, fresh.id, "expired-turn", question, 2)
            with pytest.raises(StorageError):
                await note_jobs.accept(owner, "expired-note", note_source, 2)

    run_case(business_db, scenario)
