import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

INI = Path(__file__).resolve().parents[1] / "alembic.ini"


def assert_revision(settings_url: str, inspection_url: str, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", settings_url)
    config = Config(str(INI))
    command.upgrade(config, "head")
    command.upgrade(config, "head")
    engine = create_engine(inspection_url)
    try:
        with engine.connect() as db:
            assert db.execute(text("SELECT version_num FROM alembic_version")).scalar_one() == (
                "0006_private_study_documents"
            )
    finally:
        engine.dispose()


def test_sqlite_migration(tmp_path, monkeypatch):
    database = (tmp_path / "data" / "classroom.sqlite").as_posix()
    assert_revision(f"sqlite+aiosqlite:///{database}", f"sqlite:///{database}", monkeypatch)


@pytest.mark.postgres
def test_postgres_migration(monkeypatch):
    dsn = os.getenv("TEST_POSTGRES_DSN")
    if not dsn:
        pytest.skip("TEST_POSTGRES_DSN missing")
    url = make_url(dsn).set(drivername="postgresql+psycopg").render_as_string(hide_password=False)
    assert_revision(url, url, monkeypatch)
