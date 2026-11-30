from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver


@asynccontextmanager
async def open_sqlite_checkpoints(path: Path) -> AsyncIterator[AsyncSqliteSaver]:
    """Open the local, single-worker saver. The SDK lazily sets up SQLite schema."""
    async with AsyncSqliteSaver.from_conn_string(str(path)) as saver:
        yield saver


@asynccontextmanager
async def open_postgres_checkpoints(dsn: str) -> AsyncIterator[AsyncPostgresSaver]:
    """Open a saver after a separate, serialized schema initialization."""
    async with AsyncPostgresSaver.from_conn_string(dsn) as saver:
        yield saver


async def initialize_postgres_checkpoints(dsn: str) -> None:
    """Run from a migration/bootstrap job before starting worker processes."""
    async with open_postgres_checkpoints(dsn) as saver:
        await saver.setup()
