"""Opt-in, process-local pressure guard. The durable job ledger remains authoritative."""

from collections import Counter, deque
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from enum import StrEnum
from math import isfinite
from threading import Lock
from time import monotonic
from uuid import UUID


class Lane(StrEnum):
    INVALID = "invalid"
    SESSION = "session"
    WITHDRAW = "withdraw"
    EXAM = "exam"
    RECEIPT = "receipt"
    POLL = "poll"
    READ = "read"
    WRITE = "write"
    GENERATE = "generate"
    UPLOAD = "upload"


def classify(method: str, route: str) -> Lane:
    """Only accept the matched FastAPI template, never a caller-provided label."""
    if route == "/v1/me":
        return Lane.SESSION
    if method == "DELETE" or route.endswith("/remove"):
        return Lane.WITHDRAW
    if "/mock-exams" in route or route.endswith("/submission"):
        return Lane.EXAM
    if method == "GET":
        if route == "/v1/lessons/{id}" or "/memory/operations/" in route:
            return Lane.RECEIPT
        if route.endswith("/documents") or "-jobs" in route:
            return Lane.POLL
        return Lane.READ
    if route.endswith("/documents"):
        return Lane.UPLOAD
    if route.endswith(("/lessons", "/retry", "/turns", "/notes", "-jobs")):
        return Lane.GENERATE
    return Lane.WRITE


@dataclass(frozen=True)
class Budget:
    seconds: int
    per_owner: int
    total: int
    concurrent: int

    def __post_init__(self):
        if not (
            1 <= self.seconds <= 9999
            and 1 <= self.per_owner <= self.total
            and 1 <= self.concurrent <= self.total
        ):
            raise ValueError("Invalid admission policy")


class Refused(Exception):
    def __init__(self, lane: Lane, retry: int | None):
        self.lane = lane
        self.retry = retry


class Admission:
    """One sliding log per lane. Each accepted HTTP attempt consumes one event."""

    def __init__(self, budgets: Mapping[Lane, Budget], clock: Callable[[], float] = monotonic):
        if set(budgets) != set(Lane):
            raise ValueError("Incomplete policy")
        self._limits = dict(budgets)
        self._clock = clock
        self._lock = Lock()
        self._events: dict[Lane, deque[tuple[float, UUID | None]]] = {
            lane: deque() for lane in Lane
        }
        self._active: Counter[Lane] = Counter()
        self._counts: dict[Lane, Counter[UUID | None]] = {lane: Counter() for lane in Lane}

    def _reserve(self, lane: Lane, owner: UUID | None) -> None:
        if (lane == Lane.INVALID and owner is not None) or (
            lane != Lane.INVALID and not isinstance(owner, UUID)
        ):
            raise Refused(lane, None)
        rule = self._limits[lane]
        events = self._events[lane]
        counts = self._counts[lane]
        # Essential lanes never depend on the ordinary budget's clock source.
        essential = lane in (Lane.SESSION, Lane.EXAM, Lane.WITHDRAW, Lane.RECEIPT)
        now = monotonic() if essential else self._clock()
        if not isfinite(now) or (events and now < events[-1][0] - rule.seconds):
            raise Refused(lane, None)
        while events and events[0][0] <= now:
            _, expired = events.popleft()
            counts[expired] -= 1
            if not counts[expired]:
                del counts[expired]
        if counts[owner] >= rule.per_owner:
            # A conservative window also bounds the cost of denial.
            raise Refused(lane, rule.seconds)
        if len(events) >= rule.total or self._active[lane] >= rule.concurrent:
            raise Refused(lane, None)
        events.append((now + rule.seconds, owner))
        counts[owner] += 1
        self._active[lane] += 1

    @contextmanager
    def reserve(self, lane: Lane, owner: UUID | None) -> Iterator[None]:
        with self._lock:
            try:
                self._reserve(lane, owner)
            except (OSError, RuntimeError, ValueError):
                raise Refused(lane, None) from None
        try:
            yield
        finally:
            with self._lock:
                self._active[lane] -= 1
