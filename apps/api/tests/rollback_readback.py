"""Internal readback in the previous release tree during the synthetic drill."""

import os
import sys
from pathlib import Path
from uuid import UUID

import httpx
from workflow_support import WorkflowProvider

from classroom.config import Settings
from classroom.db_runtime import run_database_task
from classroom.http.main import create_app
from classroom.runtime import open_admitted_classroom
from classroom.storage.database import open_business_database
from classroom.storage.memory import MemoryRepository
from classroom.workflow.checkpoints import open_postgres_checkpoints, open_sqlite_checkpoints


async def check():
    import classroom.http.main as previous

    assert Path(previous.__file__).resolve().is_relative_to(Path.cwd())
    url = os.environ["DATABASE_URL"]
    settings = Settings(
        _env_file=None,
        database_url=url,
        supabase_url="https://auth.classroom.invalid",
        classroom_signing_key=os.environ["DR_SIGNING"],
    )
    api = create_app(settings)
    async with (
        api.router.lifespan_context(api),
        httpx.AsyncClient(transport=httpx.ASGITransport(app=api), base_url="http://test") as client,
    ):
        assert (await client.get("/health/ready")).status_code == 200
        assert (await client.get("/health/queue")).status_code == 404
    owner, lesson, other = map(UUID, sys.argv[1:4])
    store = (
        open_postgres_checkpoints(url.replace("postgresql+psycopg:", "postgresql:"))
        if url.startswith("postgres")
        else open_sqlite_checkpoints(Path(sys.argv[4]))
    )
    async with (
        store as saver,
        open_business_database(url) as sessions,
        open_admitted_classroom(url, saver, WorkflowProvider({})) as (app, _),
    ):
        assert await MemoryRepository(sessions).get_epoch(owner) == 1
        assert await MemoryRepository(sessions).get_epoch(other) == 0
        view = await app.assessment_availability(owner, lesson)
        assert view.state == sys.argv[5]
        if view.state == "accepted":
            assert view.correct_count == 3
        else:
            assert (await app.get_result(owner, lesson)).score.correct_count == 3


if __name__ == "__main__":
    run_database_task(check(), postgres=os.environ["DATABASE_URL"].startswith("postgres"))
