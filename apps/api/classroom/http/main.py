import json
import logging
from datetime import UTC, datetime
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException

from classroom.config import Settings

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


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or Settings()
    app = FastAPI(title="Adaptive Classroom API", version="0.1.0")

    @app.middleware("http")
    async def request_context(request: Request, call_next):
        request.state.request_id = uuid4().hex
        try:
            response = await call_next(request)
        except Exception:
            response = error_response(request, 500, "internal_error", "Something went wrong.")
        response.headers["X-Request-ID"] = request.state.request_id
        response.headers["Cache-Control"] = "no-store"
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
