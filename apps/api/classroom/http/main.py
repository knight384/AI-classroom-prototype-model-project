import json
import logging
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from uuid import uuid4

import httpx
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException

from classroom.auth import SupabaseVerifier, TokenVerifier
from classroom.config import Settings
from classroom.http.account import AccountError
from classroom.http.account import router as account_router
from classroom.storage.catalog import CatalogRepository
from classroom.storage.database import open_business_database

logger = logging.getLogger("classroom.http")


class Health(BaseModel):
    status: str = "ok"
    service: str = "classroom-api"


class ErrorBody(BaseModel):
    code: str
    message: str
    request_id: str


def error_response(request: Request, status: int, code: str, message: str) -> JSONResponse:
    request_id = getattr(request.state, "request_id", None) or uuid4().hex
    return JSONResponse(
        status_code=status,
        content=ErrorBody(code=code, message=message, request_id=request_id).model_dump(),
        headers={"X-Request-ID": request_id, "Cache-Control": "no-store"},
    )


def create_app(
    settings: Settings | None = None, *, verifier: TokenVerifier | None = None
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
            app.state.verifier = verifier
            if verifier is None and config.supabase_url is not None:
                app.state.verifier = SupabaseVerifier(config, client)
            app.state.accounts = CatalogRepository(sessions)
            yield

    app = FastAPI(title="Adaptive Classroom API", version="0.1.0", lifespan=lifespan)
    app.include_router(
        account_router, responses={status: {"model": ErrorBody} for status in (401, 403, 503)}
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
            "private, no-store" if request.url.path.rstrip("/") == "/v1/me" else "no-store"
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

    @app.exception_handler(AccountError)
    async def account_error(request: Request, exc: AccountError) -> JSONResponse:
        response = error_response(request, exc.status, exc.code, exc.message)
        if exc.status == 401:
            response.headers["WWW-Authenticate"] = "Bearer"
        return response

    @app.get("/health", response_model=Health)
    @app.get("/api/v1/health", response_model=Health)
    def health() -> Health:
        return Health()

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin).rstrip("/") for origin in config.cors_origins],
        allow_methods=["GET"],
        allow_headers=["Accept"],
    )

    return app


app = create_app()
