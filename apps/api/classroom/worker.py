"""Dedicated polling worker for durable classroom commands."""

import argparse
import asyncio
import logging
import random
import signal
from collections.abc import Awaitable, Callable
from contextlib import asynccontextmanager, suppress
from datetime import timedelta
from pathlib import Path
from time import perf_counter
from uuid import UUID, uuid4

from pydantic import ValidationError
from sqlalchemy.engine import make_url

from classroom.adaptive.catalog import MVP_CURRICULUM
from classroom.application import ApplicationError, ClassroomApplication
from classroom.config import Settings
from classroom.db_runtime import run_database_task
from classroom.document_processing import extract_document
from classroom.job_contracts import JobError, JobKind, JobState, Lease
from classroom.notes import NoteService
from classroom.providers.contracts import Outcome, ProviderError
from classroom.providers.factory import open_provider
from classroom.runtime import _admit_worker, open_admitted_classroom
from classroom.storage.api_reads import ClassroomReads, ClassroomSigner
from classroom.storage.card_generation import (
    CardGenerationRepository,
    generate_cards,
)
from classroom.storage.catalog import CatalogRepository
from classroom.storage.contracts import StorageError
from classroom.storage.database import open_business_database
from classroom.storage.fencing import active_lease, admission_probe
from classroom.storage.jobs import JobRepository
from classroom.storage.note_jobs import NoteJobRepository
from classroom.storage.repository import now
from classroom.storage.study import StudyRepository
from classroom.storage.study_retention import StudyRetention
from classroom.storage.tutor_jobs import TutorJobRepository
from classroom.storage.visuals import VisualRepository
from classroom.tutor import ProviderFactory, TutorEvidenceError, TutorService
from classroom.visual_generation import generate_visual
from classroom.workflow.checkpoints import (
    initialize_postgres_checkpoints,
    open_postgres_checkpoints,
    open_sqlite_checkpoints,
)
from classroom.workflow.contracts import LessonStatus

log = logging.getLogger("classroom.worker")
TRANSIENT = {
    Outcome.TIMEOUT,
    Outcome.NETWORK,
    Outcome.UNAVAILABLE,
    Outcome.RATE_LIMIT,
    "storage_unavailable",
    "checkpoint_failure",
    "cleanup_pending",
    "extraction_timeout",
    "extraction_unavailable",
    "tutor_timeout",
}
RECOVERY = {"recovery_required", "invalid_checkpoint", "inconsistent_storage"}
PERMANENT = {item.value for item in Outcome} | {
    "not_found",
    "not_ready",
    "invalid_input",
    "inactive_account",
    "conflict",
    "stale_epoch",
    "invalid_output",
    "workflow_failure",
    "provider_failure",
    "unsupported_document",
    "invalid_tutor_evidence",
}
type AdmissionProbe = Callable[[], Awaitable[None]]


class Worker:
    def __init__(
        self,
        jobs: JobRepository,
        app: ClassroomApplication | None,
        config: Settings,
        probe: AdmissionProbe,
        tutor_provider: ProviderFactory | None = None,
    ) -> None:
        self.jobs = jobs
        self.app = app
        self.study = StudyRepository(jobs.sessions)
        self.retention = StudyRetention(jobs.sessions)
        self.tutor_provider = tutor_provider or (
            lambda: open_provider(config.model_copy(update={"llm_max_retries": 0}))
        )
        self.config = config
        self.probe = probe
        self.identity = config.worker_id or uuid4().hex

    async def _heartbeat(self, lease: Lease) -> None:
        while True:
            await asyncio.sleep(self.config.worker_heartbeat_seconds)
            try:
                async with asyncio.timeout(self.config.worker_heartbeat_seconds):
                    await self.probe()
                    await self.jobs.renew(lease, self.config.worker_lease_seconds)
            except (ApplicationError, JobError, StorageError, TimeoutError):
                log.warning("jobs.heartbeat job_id=%s outcome=lost", lease.job_id)
                raise
            log.info("jobs.heartbeat job_id=%s outcome=renewed", lease.job_id)

    async def _perform(self, lease: Lease) -> None:
        marker = active_lease.set(lease)
        admission = admission_probe.set(self.probe)
        try:
            if lease.kind == JobKind.DOCUMENT:
                document, media, data = await self.study.begin_processing(lease)
                pages = await extract_document(media, data)
                await self.study.publish(lease, document, pages)
                return
            if lease.kind == JobKind.FLASHCARD:
                card_jobs = CardGenerationRepository(self.jobs.sessions)
                source = await card_jobs.work(lease)
                key = self.config.classroom_signing_key
                reads = (
                    ClassroomReads(
                        self.jobs.sessions, ClassroomSigner(bytes.fromhex(key.get_secret_value()))
                    )
                    if key is not None
                    else None
                )
                cards, citations = await generate_cards(
                    source, lease.owner_id, self.tutor_provider, reads, self.jobs.sessions
                )
                await card_jobs.publish(lease, cards, citations)
                return
            if lease.kind in (JobKind.NOTE, JobKind.VISUAL):
                repository = VisualRepository(self.jobs.sessions)
                source = (
                    await repository.work(lease)
                    if lease.kind == JobKind.VISUAL
                    else await NoteJobRepository(self.jobs.sessions).work(lease)
                )
                key = self.config.classroom_signing_key
                reads = (
                    ClassroomReads(
                        self.jobs.sessions, ClassroomSigner(bytes.fromhex(key.get_secret_value()))
                    )
                    if key is not None
                    else None
                )
                try:
                    if lease.kind == JobKind.VISUAL:
                        visual, citations = await generate_visual(
                            self.jobs.sessions,
                            lease.owner_id,
                            source,
                            self.tutor_provider,
                            reads,
                        )
                        await repository.publish(lease, visual, citations)
                        return
                    await NoteService(self.jobs.sessions).generate(
                        lease.owner_id,
                        f"job:{lease.job_id}",
                        source,
                        self.tutor_provider,
                        reads,
                        lease=lease,
                    )
                except TutorEvidenceError:
                    raise JobError("invalid_tutor_evidence") from None
                except TimeoutError:
                    raise JobError("tutor_timeout") from None
                return
            if lease.kind == JobKind.TUTOR:
                identifier, command, question = await TutorJobRepository(self.jobs.sessions).work(
                    lease
                )
                try:
                    await TutorService(self.jobs.sessions).ask(
                        lease.owner_id,
                        identifier,
                        command,
                        question,
                        self.tutor_provider,
                        lease=lease,
                    )
                except TutorEvidenceError:
                    raise JobError("invalid_tutor_evidence") from None
                except TimeoutError:
                    raise JobError("tutor_timeout") from None
                return
            assert self.app is not None
            topic = await self.jobs.authorize(lease)
            if lease.kind == JobKind.CLEANUP:
                if await self.app.retry_checkpoint_cleanup(lease.owner_id):
                    raise JobError("cleanup_pending")
                return
            assert lease.lesson_id is not None and topic is not None
            if lease.kind == JobKind.RESUME:
                await self.app.reconcile(lease.owner_id, lease.lesson_id)
                return
            lesson = await self.app.start_lesson(lease.owner_id, topic, lesson_id=lease.lesson_id)
            if lesson.status == LessonStatus.FAILED:
                raise JobError(lesson.failure.category if lesson.failure else "provider_failure")
            if lesson.status not in {
                LessonStatus.AWAITING_ANSWERS,
                LessonStatus.PROCESSING_SUBMISSION,
                LessonStatus.GRADING,
                LessonStatus.COMPLETED,
            }:
                raise JobError("recovery_required")
        finally:
            admission_probe.reset(admission)
            active_lease.reset(marker)

    def _outcome(self, lease: Lease, code: str) -> tuple[JobState, str, float]:
        if code in RECOVERY:
            return JobState.RECOVERY_REQUIRED, code, 0
        if code in TRANSIENT:
            if lease.attempt < lease.max_attempts:
                cap = min(
                    self.config.worker_retry_max_seconds,
                    self.config.worker_retry_base_seconds * 2 ** (lease.attempt - 1),
                )
                return JobState.QUEUED, code, random.uniform(cap / 2, cap)
            return JobState.FAILED, "attempts_exhausted", 0
        return JobState.FAILED, code if code in PERMANENT else "worker_failure", 0

    async def execute(self, lease: Lease) -> None:
        started = perf_counter()
        log.info(
            "jobs.claim job_id=%s kind=%s attempt=%s queue_age_ms=%.1f",
            lease.job_id,
            lease.kind,
            lease.attempt,
            max(0, (now() - lease.created_at).total_seconds() * 1000),
        )
        await self.probe()
        try:
            await self.jobs.renew(lease, self.config.worker_lease_seconds)
        except JobError as exc:
            if exc.code != "lease_lost":
                raise
            return
        action = asyncio.create_task(self._perform(lease))
        heartbeat = asyncio.create_task(self._heartbeat(lease))
        state, failure, delay = JobState.SUCCEEDED, None, 0.0
        try:
            done, _ = await asyncio.wait((action, heartbeat), return_when=asyncio.FIRST_COMPLETED)
            if heartbeat in done and action not in done:
                try:
                    heartbeat.result()
                except JobError as exc:
                    if exc.code != "lease_lost":
                        raise
                    return
            try:
                action.result()
                if lease.kind in (
                    JobKind.DOCUMENT,
                    JobKind.TUTOR,
                    JobKind.NOTE,
                    JobKind.VISUAL,
                    JobKind.FLASHCARD,
                ):
                    return
            except (ApplicationError, StorageError, JobError, ProviderError) as exc:
                code = str(exc.outcome if isinstance(exc, ProviderError) else exc.code)
                if code == "lease_lost":
                    log.warning("jobs.abandoned job_id=%s outcome=lease_lost", lease.job_id)
                    return
                state, failure, delay = self._outcome(lease, code)
            await self.probe()
            try:
                await self.jobs.finish(lease, state, failure, delay=delay)
            except JobError as exc:
                if exc.code != "lease_lost":
                    raise
                log.warning("jobs.abandoned job_id=%s outcome=lease_lost", lease.job_id)
                return
            log.info(
                "jobs.finish job_id=%s kind=%s state=%s attempt=%s duration_ms=%.1f "
                "failure=%s retry_delay_seconds=%.2f",
                lease.job_id,
                lease.kind,
                state,
                lease.attempt,
                (perf_counter() - started) * 1000,
                failure,
                delay,
            )
        finally:
            for task in (action, heartbeat):
                if not task.done():
                    task.cancel()
            await asyncio.gather(action, heartbeat, return_exceptions=True)

    async def run(self, stop: asyncio.Event) -> None:
        tasks: set[asyncio.Task[None]] = set()
        retention_check = 0.0
        retention_enabled = any(
            (
                self.config.study_document_retention_days,
                self.config.study_conversation_retention_days,
                self.config.study_note_retention_days,
                self.config.study_pending_generation_retention_hours,
            )
        )

        async def wait_for_stop() -> None:
            with suppress(TimeoutError):
                await asyncio.wait_for(stop.wait(), self.config.worker_poll_seconds)

        try:
            log.info("jobs.worker state=started")
            while not stop.is_set():
                completed = {task for task in tasks if task.done()}
                tasks.difference_update(completed)
                for task in completed:
                    task.result()
                async with asyncio.timeout(self.config.worker_heartbeat_seconds):
                    await self.probe()
                # Sweep bounded owner-locked batches even when execution slots stay occupied.
                if retention_enabled and perf_counter() >= retention_check:
                    retention_check = perf_counter() + 60
                    cutoff = now() - timedelta(days=self.config.study_document_retention_days)
                    try:
                        if self.config.study_document_retention_days:
                            await self.study.expire(cutoff)
                        if self.app is not None:
                            await self.retention.expire(self.config)
                    except StorageError as exc:
                        log.warning("study.retention outcome=%s", exc.code)
                if len(tasks) < self.config.worker_concurrency:
                    lease = await self.jobs.claim(
                        self.identity,
                        self.config.worker_lease_seconds,
                        kind=JobKind.DOCUMENT if self.app is None else None,
                    )
                    if lease is not None:
                        if stop.is_set():
                            break
                        tasks.add(asyncio.create_task(self.execute(lease)))
                        continue
                await wait_for_stop()
            log.info("jobs.worker state=draining")
            if tasks:
                done, _ = await asyncio.wait(tasks, timeout=self.config.worker_shutdown_seconds)
                for task in done:
                    task.result()
        finally:
            for task in tasks:
                if not task.done():
                    task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            log.info("jobs.worker state=stopped")


@asynccontextmanager
async def checkpoint_store(config: Settings):
    url = make_url(config.database_url)
    if url.get_backend_name() == "postgresql":
        if config.worker_checkpoint_dsn is None:
            raise JobError("checkpoint_configuration_required")
        async with open_postgres_checkpoints(
            config.worker_checkpoint_dsn.get_secret_value()
        ) as saver:
            yield saver
        return
    if not url.database or url.database == ":memory:":
        raise JobError("checkpoint_configuration_required")
    db = Path(url.database).resolve()
    file = (config.worker_checkpoint_file or db.with_suffix(".checkpoints.sqlite")).resolve()
    if file == db or (file.exists() and db.exists() and file.samefile(db)):
        raise JobError("checkpoint_configuration_required")
    file.parent.mkdir(parents=True, exist_ok=True)
    async with open_sqlite_checkpoints(file) as saver:
        yield saver


async def run(config: Settings, args: argparse.Namespace) -> None:
    postgres = make_url(config.database_url).get_backend_name() == "postgresql"
    if args.init_checkpoints:
        if postgres:
            if config.worker_checkpoint_dsn is None:
                raise JobError("checkpoint_configuration_required")
            await initialize_postgres_checkpoints(config.worker_checkpoint_dsn.get_secret_value())
        else:
            async with checkpoint_store(config) as saver:
                await saver.setup()
        return
    async with open_business_database(config.database_url) as sessions:
        jobs = JobRepository(sessions)
        if args.job:
            print((await jobs.status(args.learner, args.job)).model_dump_json())
            return
        if not args.documents_only and config.gemini_api_key is None:
            raise JobError("gemini_configuration_required")
        stop = asyncio.Event()
        loop = asyncio.get_running_loop()
        signals = (signal.SIGINT, signal.SIGTERM)
        previous = {kind: signal.getsignal(kind) for kind in signals}
        for kind in signals:
            signal.signal(kind, lambda *_: loop.call_soon_threadsafe(stop.set))
        try:
            if args.documents_only:
                async with _admit_worker(make_url(config.database_url)) as probe:
                    await Worker(jobs, None, config, probe).run(stop)
                return
            async with (
                open_provider(config.model_copy(update={"llm_max_retries": 0})) as provider,
                checkpoint_store(config) as saver,
                open_admitted_classroom(config.database_url, saver, provider) as (app, probe),
            ):
                catalog = CatalogRepository(sessions)
                for entry in MVP_CURRICULUM.topics:
                    topic, _, _ = MVP_CURRICULUM.topic(entry.id)
                    await catalog.register_topic(topic, catalog_version=MVP_CURRICULUM.version)
                await Worker(jobs, app, config, probe).run(stop)
        finally:
            for kind, handler in previous.items():
                signal.signal(kind, handler)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--init-checkpoints", action="store_true")
    modes.add_argument("--job", type=UUID)
    modes.add_argument("--documents-only", action="store_true")
    parser.add_argument("--learner", type=UUID)
    args = parser.parse_args()
    if bool(args.job) != bool(args.learner):
        parser.error("--job and --learner are required together")
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for library in ("httpx", "httpcore", "google_genai"):
        logging.getLogger(library).setLevel(logging.WARNING)
    try:
        config = Settings()
        postgres = make_url(config.database_url).get_backend_name() == "postgresql"
        run_database_task(run(config, args), postgres=postgres)
    except ValidationError:
        raise SystemExit("Invalid worker settings.") from None
    except (JobError, ApplicationError, StorageError, ProviderError) as exc:
        code = exc.outcome if isinstance(exc, ProviderError) else exc.code
        raise SystemExit(f"Worker stopped ({code}).") from None
    except (OSError, TimeoutError):
        raise SystemExit("Worker stopped (resource_unavailable).") from None
    except Exception:
        raise SystemExit("Worker stopped (worker_failure).") from None


if __name__ == "__main__":
    main()
