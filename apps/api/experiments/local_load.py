"""Run from apps/api. Private temporary SQLite only, no graph or external providers."""

import asyncio
import hashlib
import json
import math
import os
import platform
import secrets
import tempfile
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter, process_time
from uuid import uuid4

import httpx
from alembic import command
from alembic.config import Config
from sqlalchemy.engine import make_url

from classroom.config import Settings
from classroom.http.main import create_app
from classroom.job_contracts import JobKind
from classroom.runtime import _admit_worker
from classroom.storage.card_reviews import schedule
from classroom.storage.catalog import CatalogRepository
from classroom.storage.database import open_business_database
from classroom.storage.jobs import JobRepository
from classroom.storage.mock_exams import MockAnswerCommand, MockExamRepository, MockExamSetup
from classroom.storage.repository import now
from classroom.storage.study import StudyRepository
from classroom.worker import Worker


def summary(samples):
    ordered = sorted(samples)
    result = {"n": len(samples), "max_ms": round(ordered[-1], 3)}
    for rank, minimum in ((50, 1), (95, 20), (99, 100)):
        if len(samples) >= minimum:
            result[f"p{rank}_ms"] = round(ordered[math.ceil(rank * len(samples) / 100) - 1], 3)
    return result


def peak_kib():
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        class Memory(ctypes.Structure):
            _fields_ = [
                ("size", wintypes.DWORD),
                ("faults", wintypes.DWORD),
                ("peak", ctypes.c_size_t),
                ("other", ctypes.c_size_t * 7),
            ]

        stats = Memory()
        stats.size = ctypes.sizeof(stats)
        if not ctypes.windll.psapi.GetProcessMemoryInfo(
            wintypes.HANDLE(-1), ctypes.byref(stats), stats.size
        ):
            raise ctypes.WinError()
        return stats.peak // 1024
    import resource

    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // (
        1024 if platform.system() == "Darwin" else 1
    )


async def measure(url):
    samples = defaultdict(list)
    config = Settings(
        _env_file=None,
        database_url=url,
        supabase_url="https://test.invalid",
        classroom_signing_key=secrets.token_hex(32),
    )
    api = create_app(config)
    start, cpu = perf_counter(), process_time()
    owners = [uuid4() for _ in range(10)]
    async with (
        open_business_database(url) as sessions,
        api.router.lifespan_context(api),
        httpx.AsyncClient(transport=httpx.ASGITransport(app=api), base_url="http://test") as client,
    ):
        catalog = CatalogRepository(sessions)
        docs = StudyRepository(sessions)
        exams = MockExamRepository(sessions)
        jobs = JobRepository(sessions)
        for owner in owners:
            await catalog.provision_learner(owner)

        async def read(owner, count):
            tick = perf_counter()
            response = await client.get("/health/ready")
            response.raise_for_status()
            samples[f"ready_{count}"].append((perf_counter() - tick) * 1000)
            tick = perf_counter()
            assert not await docs.list_documents(owner)
            samples[f"empty_library_{count}"].append((perf_counter() - tick) * 1000)

        for count in (1, 10):
            for _ in range(10):
                await asyncio.gather(*(read(owner, count) for owner in owners[:count]))

        for owner in owners:
            setup = MockExamSetup(topics=("ohms-law",), difficulty="mixed", questions=3, minutes=5)
            exam = await exams.start(owner, "begin", setup)
            body = MockAnswerCommand(
                revision=1, answers={q.id: q.options[0].id for q in exam.questions}
            )
            tick = perf_counter()
            result = await exams.record(owner, exam.id, body, "submit")
            samples["submit"].append((perf_counter() - tick) * 1000)
            assert result.score.correct + result.score.incorrect == 3
            for _ in range(10):
                card = uuid4()
                stamp = datetime.now(UTC)
                tick = perf_counter()
                reviewed = schedule(card, "good", stamp, None)
                samples["schedule"].append((perf_counter() - tick) * 1000)
                assert reviewed.due > stamp

        pending = {}
        body = b"Voltage and current. " * 40
        for owner in owners:
            doc = await docs.accept(
                owner,
                "lesson.txt",
                "text/plain",
                hashlib.sha256(body).hexdigest(),
                body,
                uuid4(),
                3,
            )
            pending[owner] = doc.id
        async with _admit_worker(make_url(url)):
            abandoned = await jobs.claim("stopped", 0, kind=JobKind.DOCUMENT)
        drain = perf_counter()
        recovered = False
        async with _admit_worker(make_url(url)) as probe:
            worker = Worker(jobs, None, config, probe)
            for _ in owners:
                lease = await jobs.claim(worker.identity, 60, kind=JobKind.DOCUMENT)
                assert lease and lease.owner_id in pending
                samples["age_at_claim"].append((now() - lease.created_at).total_seconds() * 1000)
                if lease.job_id == abandoned.job_id:
                    assert lease.generation > abandoned.generation
                    recovered = True
                tick = perf_counter()
                await worker.execute(lease)
                samples["document"].append((perf_counter() - tick) * 1000)
                page = await docs.page(lease.owner_id, pending.pop(lease.owner_id), 1)
                assert page.text.strip() == body.decode().strip()
        assert recovered and not pending
        throughput = len(owners) / (perf_counter() - drain)
    return {
        "python": platform.python_version(),
        "os": platform.system(),
        "wall_s": round(perf_counter() - start, 3),
        "process_cpu_s": round(process_time() - cpu, 3),
        "peak_process_kib": peak_kib(),
        "documents_per_second": round(throughput, 3),
        "errors": 0,
        "samples": {name: summary(series) for name, series in samples.items()},
    }


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    with tempfile.TemporaryDirectory() as temp:
        db = Path(temp) / "synthetic.sqlite"
        url = f"sqlite+aiosqlite:///{db.as_posix()}"
        os.environ["DATABASE_URL"] = url
        command.upgrade(Config("alembic.ini"), "head")
        report = asyncio.run(asyncio.wait_for(measure(url), timeout=240))
        report["sqlite_bytes"] = db.stat().st_size
        print(json.dumps(report, indent=2))
