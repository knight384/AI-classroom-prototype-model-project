import asyncio
import sys
from collections.abc import Coroutine
from typing import Any


def run_database_task[T](task: Coroutine[Any, Any, T], *, postgres: bool) -> T:
    """Use the event loop supported by async psycopg on Windows."""
    loop_factory = asyncio.SelectorEventLoop if postgres and sys.platform == "win32" else None
    return asyncio.run(task, loop_factory=loop_factory)
