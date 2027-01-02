import asyncio
import json
import logging
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import httpx
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException

from classroom.admission import Admission, Refused
from classroom.api_signing import ClassroomSigner
from classroom.auth import SupabaseVerifier, TokenVerifier
from classroom.config import Settings
from classroom.http.account import AccountError
from classroom.http.account import router as account_router
from classroom.http.bounds import ClassroomBodyLimit
from classroom.http.classroom import router as classroom_router
from classroom.http.decks import router as deck_router
from classroom.http.exam_goals import router as exams_router
from classroom.http.mock_exams import router as mock_exam_router
from classroom.http.notes import router as note_router
from classroom.http.study import router as study_router
from classroom.http.tutor import router as tutor_router
from classroom.http.visuals import router as visual_router
from classroom.job_contracts import JobError
from classroom.providers.factory import open_provider
from classroom.storage.api_reads import ClassroomReads
from classroom.storage.catalog import CatalogRepository
from classroom.storage.commands import ClassroomCommands
from classroom.storage.contracts import StorageError
from classroom.storage.database import open_business_database
from classroom.storage.jobs import JobRepository
from classroom.storage.models import IdempotencyRecord, Job, Quiz
from classroom.tutor import ProviderFactory

logger = logging.getLogger("classroom.http")


class Health(BaseModel):
    status: str = "ok"
    service: str = "classroom-api"


class ErrorBody(BaseModel):
    code: str
    message: str
    request_id: str


_CLASSROOM_ERRORS = {
    "not_found": (404, "Resource not found."),
    "inactive_account": (403, "Account access is disabled."),
    "conflict": (409, "The request conflicts with the current resource."),
    "not_ready": (409, "The lesson is not ready."),
    "stale_epoch": (409, "The lesson context has expired."),
    "invalid_gate": (409, "Refresh the lesson before submitting."),
    "gate_expired": (409, "The assessment window has expired."),
    "recovery_required": (409, "The assessment needs recovery."),
    "invalid_input": (422, "Request validation failed."),
    "invalid_cursor": (422, "The page cursor is invalid or expired."),
    "queue_full": (429, "Too much work is already queued."),
    "rate_limited": (429, "The classroom command limit was reached."),
    "catalog_unavailable": (503, "The classroom curriculum is unavailable."),
    "storage_unavailable": (503, "The classroom database is unavailable."),
}


def error_response(request: Request, status: int, code: str, message: str) -> JSONResponse:
    request_id = getattr(request.state, "request_id", None) or uuid4().hex
    return JSONResponse(
        status_code=status,
        content=ErrorBody(code=code, message=message, request_id=request_id).model_dump(),
        headers={"X-Request-ID": request_id, "Cache-Control": "no-store"},
    )


def create_app(
    settings: Settings | None = None,
    *,
    verifier: TokenVerifier | None = None,
    admission: Admission | None = None,
    tutor_provider: ProviderFactory | None = None,
) -> FastAPI:
    config = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        async with (
            httpx.AsyncClient(
                trust_env=False, timeout=config.supabase_auth_timeout_seconds
            ) as client,
            open_business_database(config.database_url) as sessions,
        ):
            if admission is not None:
                sessions.configure(info={"study_queue_limit": config.worker_owner_queue_limit})
            app.state.verifier = verifier
            if verifier is None and config.supabase_url is not None:
                app.state.verifier = SupabaseVerifier(config, client)
            app.state.accounts = CatalogRepository(sessions)
            app.state.commands = ClassroomCommands(sessions, config)
            app.state.jobs = JobRepository(sessions)
            app.state.classroom_sessions = sessions
            app.state.study_uploads = asyncio.Semaphore(2)
            app.state.study_settings = config
            app.state.tutor_slots = asyncio.Semaphore(2)
            app.state.tutor_provider = tutor_provider or (lambda: open_provider(config))
            key = config.classroom_signing_key
            app.state.classroom_reads = (
                ClassroomReads(sessions, ClassroomSigner(bytes.fromhex(key.get_secret_value())))
                if key
                else None
            )
            yield

    app = FastAPI(title="Adaptive Classroom API", version="0.1.0", lifespan=lifespan)
    app.state.admission = admission
    app.include_router(
        account_router, responses={status: {"model": ErrorBody} for status in (401, 403, 429, 503)}
    )
    app.include_router(
        classroom_router,
        responses={
            status: {"model": ErrorBody} for status in (401, 403, 404, 409, 413, 422, 429, 503)
        },
    )

    app.include_router(
        study_router,
        responses={
            status: {"model": ErrorBody}
            for status in (401, 403, 404, 408, 409, 413, 415, 422, 429, 503)
        },
    )

    app.include_router(
        tutor_router, responses={429: {"model": ErrorBody}, 503: {"model": ErrorBody}}
    )
    app.include_router(
        note_router, responses={429: {"model": ErrorBody}, 503: {"model": ErrorBody}}
    )
    app.include_router(
        visual_router, responses={429: {"model": ErrorBody}, 503: {"model": ErrorBody}}
    )
    app.include_router(
        deck_router, responses={429: {"model": ErrorBody}, 503: {"model": ErrorBody}}
    )
    app.include_router(
        exams_router, responses={429: {"model": ErrorBody}, 503: {"model": ErrorBody}}
    )
    app.include_router(
        mock_exam_router, responses={429: {"model": ErrorBody}, 503: {"model": ErrorBody}}
    )

    @app.middleware("http")
    async def request_context(request: Request, call_next):
        request.state.request_id = uuid4().hex
        try:
            response = await call_next(request)
        except Exception:
            response = error_response(request, 500, "internal_error", "Something went wrong.")
        response.headers["X-Request-ID"] = request.state.request_id
        response.headers["Cache-Control"] = (
            "private, no-store" if request.url.path.startswith("/v1/") else "no-store"
        )
        event = {
            "timestamp": datetime.now(UTC).isoformat(),
            "event": "http.request",
            "request_id": request.state.request_id,
            "method": request.method,
            "status": response.status_code,
        }
        level = logging.ERROR if response.status_code >= 500 else logging.INFO
        logger.log(level, json.dumps(event))
        return response

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException) -> JSONResponse:
        response = error_response(request, exc.status_code, "http_error", "Request failed.")
        if exc.headers:
            response.headers.update(exc.headers)
        return response

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, _exc: RequestValidationError) -> JSONResponse:
        return error_response(request, 422, "invalid_request", "Request validation failed.")

    @app.exception_handler(Refused)
    async def refusal(request: Request, exc: Refused) -> JSONResponse:
        limited = exc.retry is not None
        logger.info(
            json.dumps(
                {
                    "event": "admission",
                    "policy": "local-v1",
                    "lane": exc.lane.value,
                    "decision": "limited" if limited else "unavailable",
                    "retry_seconds": exc.retry,
                    "request_id": request.state.request_id,
                }
            )
        )
        if not limited:
            return error_response(
                request, 503, "admission_unavailable", "Service temporarily unavailable."
            )
        response = error_response(request, 429, "rate_limited", "Please wait before trying again.")
        response.headers["Retry-After"] = str(exc.retry)
        return response

    @app.exception_handler(AccountError)
    async def account_error(request: Request, exc: AccountError) -> JSONResponse:
        response = error_response(request, exc.status, exc.code, exc.message)
        if exc.status == 429:
            response.headers["Retry-After"] = "60"
        if exc.status == 401:
            response.headers["WWW-Authenticate"] = "Bearer"
        return response

    @app.exception_handler(JobError)
    @app.exception_handler(StorageError)
    async def classroom_error(request: Request, exc: JobError | StorageError) -> JSONResponse:
        code = str(exc.code)
        if code not in _CLASSROOM_ERRORS:
            code = "storage_unavailable"
        status, message = _CLASSROOM_ERRORS[code]
        response = error_response(request, status, code, message)
        if status == 429:
            response.headers["Retry-After"] = "60"
        return response

    @app.get("/health", response_model=Health)
    @app.get("/api/v1/health", response_model=Health)
    @app.get("/health/live", response_model=Health)
    def health() -> Health:
        return Health()

    @app.get("/health/ready", response_model=Health, responses={503: {"model": ErrorBody}})
    async def readiness(request: Request) -> Health | JSONResponse:
        state = request.app.state
        try:
            if getattr(state, "verifier", None) and state.classroom_reads:
                async with asyncio.timeout(2), state.classroom_sessions() as session:
                    await session.execute(select(Quiz.gate_id).limit(1))
                    await session.execute(select(IdempotencyRecord.job_id).limit(1))
                return Health()
        except (SQLAlchemyError, TimeoutError):
            pass
        return error_response(request, 503, "not_ready", "Classroom API is unavailable.")

    @app.get("/health/queue", response_model=Health, responses={503: {"model": ErrorBody}})
    async def queue_health(request: Request) -> Health | JSONResponse:
        """Detect overdue work independently of API readiness. Idle is not a heartbeat."""
        state = request.app.state
        try:
            if getattr(state, "verifier", None) and state.classroom_reads:
                async with asyncio.timeout(2), state.classroom_sessions() as session:
                    cutoff = datetime.now(UTC)
                    stalled = await session.scalar(
                        select(Job.id)
                        .where(
                            ((Job.state == "running") & (Job.lease_until <= cutoff))
                            | (
                                (Job.state == "queued")
                                & (
                                    Job.scheduled_at
                                    <= cutoff - timedelta(seconds=config.worker_lease_seconds)
                                )
                            )
                        )
                        .limit(1)
                    )
                    if stalled is None:
                        return Health()
        except (SQLAlchemyError, TimeoutError):
            pass
        return error_response(request, 503, "queue_degraded", "Queue health is unavailable.")

    app.add_middleware(ClassroomBodyLimit)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin).rstrip("/") for origin in config.cors_origins],
        allow_methods=["GET"],
        allow_headers=["Accept"],
    )

    return app


app = create_app()
