import asyncio
import logging
from collections.abc import Iterator
from contextlib import contextmanager
from time import perf_counter

from classroom.providers.contracts import Outcome

logger = logging.getLogger(__name__)
_SAFE_OUTCOMES = {item.value for item in Outcome} | {
    "not_found",
    "not_ready",
    "invalid_input",
    "conflict",
    "stale_epoch",
    "storage_unavailable",
    "inconsistent_storage",
    "recovery_required",
    "invalid_submission",
    "checkpoint_failure",
    "invalid_checkpoint",
    "workflow_failure",
    "worker_closed",
    "worker_busy",
    "worker_lock_unavailable",
}


@contextmanager
def measure(kind: str, operation: str) -> Iterator[None]:
    started = perf_counter()
    status = "success"
    try:
        yield
    except asyncio.CancelledError:
        status = "cancelled"
        raise
    except Exception as exc:
        code = getattr(exc, "code", None) or getattr(exc, "outcome", None)
        status = str(code) if isinstance(code, str) and code in _SAFE_OUTCOMES else "failed"
        raise
    finally:
        logger.info(
            "classroom.%s operation=%s outcome=%s duration_ms=%.2f",
            kind,
            operation,
            status,
            (perf_counter() - started) * 1000,
        )
