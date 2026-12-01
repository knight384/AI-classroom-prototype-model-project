"""Resource composition and single-worker admission for the classroom application."""

import sys
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path

from langgraph.checkpoint.base import BaseCheckpointSaver
from sqlalchemy import func, select
from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import NullPool

from classroom.adaptive.service import AdaptiveClassroom
from classroom.agents.classmate import ClassmateAgent
from classroom.agents.quiz_master import QuizMasterAgent
from classroom.agents.teacher import TeacherAgent
from classroom.agents.tracker import TrackerAgent
from classroom.application import ApplicationError, ClassroomApplication
from classroom.providers.contracts import LLMProvider
from classroom.storage.assessment import AssessmentRepository
from classroom.storage.catalog import CatalogRepository
from classroom.storage.database import create_business_engine, open_business_database
from classroom.storage.memory import MemoryRepository
from classroom.storage.service import PersistentClassroom, StudentMemoryService
from classroom.workflow.engine import ClassroomEngine

# Database-local PostgreSQL advisory-lock namespace for this application.
_WORKER_LOCK = 1532026625


@contextmanager
def _file_guard(database: Path) -> Iterator[None]:
    path = database.resolve().with_suffix(database.suffix + ".classroom-worker.lock")
    try:
        handle = path.open("a+b")
    except OSError:
        raise ApplicationError("worker_lock_unavailable") from None
    with handle:
        try:
            if sys.platform == "win32":
                import msvcrt

                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise ApplicationError("worker_busy") from None
        # Closing the descriptor releases either OS lock.
        yield


@asynccontextmanager
async def _admit_worker(url: URL) -> AsyncIterator[None]:
    if url.get_backend_name() == "sqlite":
        if not url.database or url.database == ":memory:" or url.query:
            raise ApplicationError("file_required")
        with _file_guard(Path(url.database)):
            yield
        return
    if url.get_backend_name() != "postgresql":
        raise ApplicationError("unsupported_database")
    engine = create_business_engine(url, poolclass=NullPool)
    try:
        async with engine.connect() as connection:
            await connection.execution_options(isolation_level="AUTOCOMMIT")
            acquired = await connection.scalar(select(func.pg_try_advisory_lock(_WORKER_LOCK)))
            if not acquired:
                raise ApplicationError("worker_busy")
            # Dedicated connection. Closing it releases the session lock.
            yield
    except SQLAlchemyError:
        raise ApplicationError("worker_lock_unavailable") from None
    finally:
        await engine.dispose()


@asynccontextmanager
async def open_classroom_application(
    database_url: str | URL, saver: BaseCheckpointSaver, provider: LLMProvider
) -> AsyncIterator[ClassroomApplication]:
    url = make_url(database_url)
    async with _admit_worker(url), open_business_database(url) as sessions:
        catalog = CatalogRepository(sessions)
        memory = MemoryRepository(sessions)
        assessments = AssessmentRepository(sessions)
        engine = ClassroomEngine(
            saver=saver,
            teacher=TeacherAgent(provider),
            quiz_master=QuizMasterAgent(provider),
            classmate=ClassmateAgent(provider),
            tracker=TrackerAgent(provider),
        )
        clearing = StudentMemoryService(memory, engine)
        persistent = PersistentClassroom(assessments, clearing, engine)
        adaptive = AdaptiveClassroom(catalog, memory, persistent)
        app = ClassroomApplication(catalog, adaptive, assessments, memory, clearing, persistent)
        try:
            yield app
        finally:
            app.close()
