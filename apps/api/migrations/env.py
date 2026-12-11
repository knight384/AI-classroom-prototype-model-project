from pathlib import Path

from alembic import context
from sqlalchemy import pool
from sqlalchemy.engine import Connection, make_url

from classroom.config import Settings
from classroom.db_runtime import run_database_task
from classroom.storage import decks, note_jobs, notes, study, tutor, tutor_jobs  # noqa: F401 (register mapped tables)
from classroom.storage.card_generation import FlashcardGeneration  # noqa: F401
from classroom.storage.card_reviews import FlashcardReview  # noqa: F401
from classroom.storage.checklists import StudyChecklist  # noqa: F401
from classroom.storage.database import create_business_engine
from classroom.storage.exam_goals import ExamGoal  # noqa: F401
from classroom.storage.mock_exams import MockAttempt  # noqa: F401
from classroom.storage.models import Base
from classroom.storage.visuals import SavedVisual  # noqa: F401 (register mapped table)

url = make_url(Settings().database_url)


def migrate(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_online() -> None:
    if url.get_backend_name() == "sqlite" and url.database not in (None, "", ":memory:"):
        Path(url.database).parent.mkdir(parents=True, exist_ok=True)
    engine = create_business_engine(url, poolclass=pool.NullPool)
    try:
        async with engine.connect() as connection:
            await connection.run_sync(migrate)
    finally:
        await engine.dispose()


if context.is_offline_mode():
    context.configure(url=url, literal_binds=True, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
else:
    run_database_task(run_online(), postgres=url.get_backend_name() == "postgresql")
