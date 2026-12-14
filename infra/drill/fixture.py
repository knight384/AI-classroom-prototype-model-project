"""Synthetic container fixture, mounted only by the isolated drill."""

import asyncio
import json
import os
import signal
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from uuid import UUID

import httpx
import uvicorn
from browser_server import BrowserProvider
from classroom.application import ApplicationError
from classroom.auth import SupabaseVerifier
from classroom.config import Settings
from classroom.http.main import create_app
from classroom.runtime import _admit_worker, open_admitted_classroom
from classroom.storage.database import open_business_database
from classroom.storage.jobs import JobRepository
from classroom.worker import Worker
from classroom.workflow.checkpoints import open_postgres_checkpoints
from sqlalchemy.engine import make_url


@asynccontextmanager
async def provider():
    yield BrowserProvider()


async def monitor(sessions, app, config, probe, stop, path):
    async def observed():
        await probe()
        path.touch()

    path.unlink(missing_ok=True)
    try:
        await Worker(JobRepository(sessions), app, config, observed, provider).run(stop)
    finally:
        path.unlink(missing_ok=True)


async def main(mode):
    config = Settings(_env_file=None, worker_poll_seconds=0.15)
    url = make_url(config.database_url)
    if (
        os.environ.get("DRILL_ONLY") != "synthetic"
        or url.host != "db"
        or url.database != "drill"
        or url.query
        or config.gemini_api_key is not None
        or os.environ.get("APP_ENV") != "development"
    ):
        raise RuntimeError("isolated fixture required")
    if mode == "api":

        def keys(_):
            return httpx.Response(
                200, json=json.loads(Path("/keys/jwks.json").read_bytes())
            )

        async with httpx.AsyncClient(transport=httpx.MockTransport(keys)) as client:
            app = create_app(
                config,
                verifier=SupabaseVerifier(config, client),
                tutor_provider=provider,
            )
            await uvicorn.Server(
                uvicorn.Config(app, host="0.0.0.0", port=8000, access_log=False)
            ).serve()
    elif mode == "check-lock":
        try:
            async with _admit_worker(url):
                raise RuntimeError("missing worker guard")
        except ApplicationError as error:
            if str(error) != "worker_busy":
                raise
    elif mode == "worker":
        stop = asyncio.Event()
        asyncio.get_running_loop().add_signal_handler(signal.SIGTERM, stop.set)
        dsn = url.set(drivername="postgresql").render_as_string(hide_password=False)
        async with (
            open_business_database(url) as sessions,
            open_postgres_checkpoints(dsn) as saver,
            open_admitted_classroom(url, saver, BrowserProvider()) as (app, probe),
        ):
            await app.bootstrap_synthetic(UUID("96c289d7-76ef-4e17-aa2a-81260ec864eb"))
            await monitor(sessions, app, config, probe, stop, Path("/tmp/heartbeat"))
    else:
        raise ValueError("unknown mode")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
