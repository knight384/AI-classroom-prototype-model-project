"""Run explicitly from apps/api with tests and this directory on PYTHONPATH."""

import asyncio

import pytest
from alembic import command
from alembic.config import Config
from classroom.config import Settings
from classroom.storage.database import open_business_database
from fixture import monitor
from run import prepare


def test_idle_monitor(tmp_path, monkeypatch):
    url = f"sqlite+aiosqlite:///{tmp_path.as_posix()}/local.sqlite"
    monkeypatch.setenv("DATABASE_URL", url)
    command.upgrade(Config("alembic.ini"), "head")

    async def run():
        beat = tmp_path / "heartbeat"
        stop = asyncio.Event()
        async with open_business_database(url) as sessions:

            async def observe():
                if beat.exists():
                    stop.set()

            settings = Settings(_env_file=None, worker_poll_seconds=0.1)
            await asyncio.wait_for(
                monitor(sessions, None, settings, observe, stop, beat), 5
            )
            assert stop.is_set() and not beat.exists()
            stop.clear()

            async def lost():
                raise RuntimeError("admission lost")

            with pytest.raises(RuntimeError, match="admission lost"):
                await monitor(sessions, None, settings, lost, stop, beat)
            assert not beat.exists()

    asyncio.run(run())


def test_private_inputs(tmp_path):
    prepare(tmp_path)
    assert "http://api:" in (tmp_path / "provider.mjs").read_text(encoding="utf8")
    assert not list((tmp_path / "keys").iterdir())
    assert all(p.suffix == ".py" for p in (tmp_path / "fixture").iterdir())
