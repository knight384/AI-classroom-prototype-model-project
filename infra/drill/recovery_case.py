"""One isolated application process per stage. No network providers."""

import hashlib
import json
import os
import secrets
import sys
from contextlib import asynccontextmanager
from datetime import timedelta
from pathlib import Path
from uuid import UUID, uuid4

import httpx
from alembic import command
from alembic.config import Config
from classroom.auth import Principal
from classroom.config import Settings
from classroom.db_runtime import run_database_task
from classroom.http.main import create_app
from classroom.job_contracts import CommandReceipt, JobError, JobKind, JobState, Lease
from classroom.runtime import open_admitted_classroom
from classroom.storage.commands import ClassroomCommands
from classroom.storage.database import open_business_database
from classroom.storage.jobs import JobRepository
from classroom.storage.memory import MemoryRepository
from classroom.storage.models import Job
from classroom.storage.repository import now
from classroom.storage.study import StudyRepository
from classroom.storage.study_originals import StudyOriginal
from classroom.tutor import TutorService
from classroom.tutor_contracts import GeneratedAnswer, TutorQuestion
from classroom.worker import Worker
from classroom.workflow.checkpoints import (
    initialize_postgres_checkpoints,
    open_postgres_checkpoints,
)
from pydantic import TypeAdapter
from sqlalchemy import func, select, text, update
from workflow_support import WorkflowProvider, answers_for

SCHEMA = "0023_mock_exam_attempts"


async def health(url, expected=None):
    api = create_app(
        Settings(
            _env_file=None,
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
        codes = [
            (await client.get("/health/" + route)).status_code
            for route in ("live", "ready", "queue")
        ]
        assert codes[:2] == [200, 200] and codes[2] in (200, 503)
        if expected:
            assert codes[2] == expected
        return codes


async def linked_turns(sessions, owner, data, *, seed=False, withdrawn=False):
    tutor = TutorService(sessions)

    class Synthetic(WorkflowProvider):
        async def generate_structured(self, request, response_model):
            assert response_model is GeneratedAnswer
            [source] = json.loads(request.prompt)["excerpts"]
            return self.response(GeneratedAnswer(answer=source["text"], citations=(1,)))

    @asynccontextmanager
    async def provider():
        yield Synthetic()

    if seed:
        room = await tutor.create(owner, "Synthetic study")
        data["room"] = str(room.id)
        for name, question in (("kept", "voltage"), ("removed", "withdraw")):
            await tutor.ask(
                owner,
                room.id,
                name,
                TutorQuestion(question=question, documents=(UUID(data[name]),)),
                provider,
            )
    view, _ = await tutor.snapshot(owner, UUID(data["room"]))
    retained, deleted = view.turns
    for name, turn, expected_body in (
        ("kept", retained, "Current and voltage."),
        ("removed", deleted, "Withdraw me."),
    ):
        if name == "removed" and withdrawn:
            assert turn.withdrawn and turn.answer is None and not turn.citations
        else:
            [citation] = turn.citations
            assert citation.page == 1 and citation.document_id == UUID(data[name])
            assert citation.text == turn.answer == expected_body


async def exercise(stage, data, quiz, *, expected_schema=SCHEMA):
    if stage == "reconcile" and data.get("candidate") and "receipt" in data:
        incomplete = data.copy()
        del incomplete["receipt"]
        try:
            await exercise(stage, incomplete, quiz, expected_schema=expected_schema)
        except RuntimeError as error:
            if str(error) != "withdrawal reconciliation incomplete":
                raise
        else:
            raise AssertionError("incomplete withdrawal accepted")
    url = os.environ["DATABASE_URL"]
    dsn = url.replace("postgresql+psycopg:", "postgresql:")
    owner, other = UUID(data["owner"]), UUID(data["other"])
    principal = Principal(owner)
    if stage == "seed":
        await initialize_postgres_checkpoints(dsn)
    async with open_business_database(url) as sessions:
        docs = StudyRepository(sessions)
        memory = MemoryRepository(sessions)
        async with sessions() as session:
            assert (
                await session.scalars(text("select version_num from alembic_version"))
            ).all() == [expected_schema]
        if stage != "seed":
            assert (
                await memory.get_epoch(owner) == 1
                and await memory.get_epoch(other) == 0
            )
            assert not await docs.list_documents(other)
            kept, removed = UUID(data["kept"]), UUID(data["removed"])
            assert (await docs.page(owner, kept, 1)).text == "Current and voltage."
            expected = [data["owner"], data["removed"]]
            if stage in ("withdraw", "reconcile", "recover", "completed"):
                if stage != "withdraw" and data.get("receipt") != expected:
                    raise RuntimeError("withdrawal reconciliation incomplete")
                if stage in ("withdraw", "reconcile"):
                    assert (await docs.page(owner, removed, 1)).text == "Withdraw me."
                    await docs.delete(owner, removed)
                assert [d.id for d in await docs.list_documents(owner)] == [kept]
                async with sessions() as session:
                    assert (
                        await session.scalar(
                            select(func.count()).select_from(StudyOriginal)
                        )
                        == 1
                    )
                if data.get("candidate"):
                    await linked_turns(sessions, owner, data, withdrawn=True)
                if stage == "withdraw":
                    return dict(data, receipt=expected)
                if stage == "reconcile":
                    return data
            else:
                assert stage == "paused"
                if data.get("candidate"):
                    await linked_turns(sessions, owner, data)
                assert (await docs.page(owner, removed, 1)).text == "Withdraw me."

        async with (
            open_postgres_checkpoints(dsn) as saver,
            open_admitted_classroom(url, saver, WorkflowProvider(quiz)) as (app, probe),
        ):
            jobs = JobRepository(sessions)
            commands = ClassroomCommands(sessions)
            worker = Worker(jobs, app, Settings(_env_file=None), probe)
            if stage == "seed":
                await app.bootstrap_synthetic(owner)
                await app.bootstrap_synthetic(other)
                await memory.advance_epoch(owner)
                for name, body in (
                    ("kept", b"Current and voltage."),
                    ("removed", b"Withdraw me."),
                ):
                    doc = await docs.accept(
                        owner,
                        name + ".txt",
                        "text/plain",
                        hashlib.sha256(body).hexdigest(),
                        body,
                        uuid4(),
                        3,
                    )
                    await worker.execute(await jobs.claim(worker.identity, 60))
                    assert (await docs.page(owner, doc.id, 1)).text == body.decode()
                    data[name] = str(doc.id)
                if data.get("candidate"):
                    await linked_turns(sessions, owner, data, seed=True)
                prep = await commands.prepare(principal, "ohms-law", "start")
                await worker.execute(await jobs.claim(worker.identity, 60))
                lesson = await app.get_lesson(owner, prep.lesson_id)
                receipt = await commands.submit(
                    principal, prep.lesson_id, answers_for(lesson), "grade"
                )
                stale = await jobs.claim(worker.identity, 60)
                pending = await commands.prepare(
                    Principal(other), "electric-power", "pending"
                )
                data.update(
                    grade=receipt.model_dump(mode="json"),
                    pending=str(pending.job_id),
                    lease=TypeAdapter(Lease).dump_python(stale, mode="json"),
                )
            grade = CommandReceipt.model_validate(data["grade"])
            pending_id = UUID(data["pending"])
            try:
                await jobs.status(other, grade.job_id)
            except JobError as exc:
                assert exc.code == "not_found"
            else:
                raise AssertionError("cross-owner access")
            view = await app.assessment_availability(owner, grade.lesson_id)
            if stage != "completed":
                assert view.state == "accepted" and view.correct_count == 3
                assert (await jobs.status(other, pending_id)).state == JobState.QUEUED
                assert (
                    await jobs.status(owner, grade.job_id)
                ).state == JobState.RUNNING
            data["health"] = [await health(url)]
            if stage == "recover":
                stale = TypeAdapter(Lease).validate_json(json.dumps(data["lease"]))
                answers = answers_for(await app.get_lesson(owner, grade.lesson_id))
                assert (
                    await commands.submit(principal, grade.lesson_id, answers, "grade")
                    == grade
                )
                async with sessions.begin() as session:
                    await session.execute(
                        update(Job)
                        .where(Job.id == stale.job_id)
                        .values(lease_until=now() - timedelta(seconds=1))
                    )
                data["health"].append(await health(url, 503))
                lease = await jobs.claim(worker.identity, 60, kind=JobKind.RESUME)
                assert lease.generation > stale.generation
                try:
                    await jobs.finish(stale, JobState.SUCCEEDED)
                except JobError as exc:
                    assert exc.code == "lease_lost"
                else:
                    raise AssertionError("stale publication")
                await worker.execute(lease)
                await worker.execute(await jobs.claim(worker.identity, 60))
                data["health"].append(await health(url, 200))
            if stage in ("recover", "completed"):
                assert (
                    await app.get_result(owner, grade.lesson_id)
                ).score.correct_count == 3
                assert (
                    await jobs.status(other, pending_id)
                ).state == JobState.SUCCEEDED
            return data


if __name__ == "__main__":
    import re
    import resource

    if not __debug__ or not re.fullmatch(
        r"postgresql\+psycopg://drill:[a-f0-9]{48}@db/drill", os.environ["DATABASE_URL"]
    ):
        raise SystemExit(2)
    stage = sys.argv[1]
    if stage == "seed":
        command.upgrade(Config("alembic.ini"), "head")
    quiz = json.loads(Path("/probe/quiz.json").read_text())
    result = run_database_task(
        exercise(stage, json.load(sys.stdin), quiz), postgres=True
    )
    result["rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print("RESULT=" + json.dumps(result))
