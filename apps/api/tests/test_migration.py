import os
from pathlib import Path
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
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
            expected = ScriptDirectory.from_config(config).get_current_head()
            assert (
                db.execute(text("SELECT version_num FROM alembic_version")).scalar_one() == expected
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


def test_existing_document_bytes_survive_private_storage_migration(tmp_path, monkeypatch):
    database = (tmp_path / "previous.sqlite").as_posix()
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{database}")
    config = Config(str(INI))
    command.upgrade(config, "0013_office_media_types")
    owner, document = uuid4().hex, uuid4().hex
    body = b"Existing private study material."
    engine = create_engine(f"sqlite:///{database}")
    try:
        with engine.begin() as connection:
            connection.execute(
                text("INSERT INTO learners (id, created_at) VALUES (:id, CURRENT_TIMESTAMP)"),
                {"id": owner},
            )
            connection.execute(
                text(
                    "INSERT INTO study_documents "
                    "(id, owner_id, name, media_type, digest, size_bytes, "
                    "page_count, original, pages, created_at) "
                    "VALUES (:id, :owner, 'old.txt', 'text/plain', 'fixture', :size, 1, :body, "
                    "'[\"Existing private study material.\"]', CURRENT_TIMESTAMP)"
                ),
                {"id": document, "owner": owner, "size": len(body), "body": body},
            )
        command.upgrade(config, "head")
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT owner_id, document_id, body FROM study_originals")
            ).one()
            assert result == (owner, document, body)
            columns = connection.execute(text("PRAGMA table_info(study_documents)")).all()
            assert "original" not in {column[1] for column in columns}
    finally:
        engine.dispose()
