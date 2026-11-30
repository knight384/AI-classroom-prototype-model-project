from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy import event
from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import Pool


def create_business_engine(url: str | URL, *, poolclass: type[Pool] | None = None) -> AsyncEngine:
    options = {} if poolclass is None else {"poolclass": poolclass}
    engine = create_async_engine(url, hide_parameters=True, **options)
    if engine.url.get_backend_name() == "sqlite":

        @event.listens_for(engine.sync_engine, "connect")
        def enable_foreign_keys(connection, _record):
            cursor = connection.cursor()
            try:
                cursor.execute("PRAGMA foreign_keys=ON")
            finally:
                cursor.close()

    return engine


@asynccontextmanager
async def open_business_database(url: str | URL) -> AsyncIterator[async_sessionmaker[AsyncSession]]:
    engine = create_business_engine(url)
    try:
        yield async_sessionmaker(engine, expire_on_commit=False)
    finally:
        await engine.dispose()
