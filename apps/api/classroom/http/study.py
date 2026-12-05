import asyncio
import hashlib
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Header, Request, Response

from classroom.http.account import AccountError
from classroom.http.classroom import Owner
from classroom.storage.study import StudyRepository
from classroom.study_contracts import StudyDocumentView, StudyPage
from classroom.study_extract import MAX_BYTES

router = APIRouter(prefix="/v1/study/documents")
Name = Annotated[
    str,
    Header(
        alias="X-Document-Name",
        min_length=5,
        max_length=120,
        pattern=r"^[A-Za-z0-9][A-Za-z0-9 ._()-]*\.(txt|pdf)$",
    ),
]


def repository(request: Request) -> StudyRepository:
    return StudyRepository(request.app.state.classroom_sessions)


def invalid_document() -> AccountError:
    return AccountError(
        422, "unsupported_document", "The document has no supported, readable text."
    )


@router.post(
    "",
    status_code=202,
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                media: {"schema": {"type": "string", "format": "binary"}}
                for media in ("text/plain", "application/pdf")
            },
        }
    },
)
async def upload(
    request: Request,
    owner: Owner,
    name: Name,
    command: Annotated[UUID, Header(alias="Idempotency-Key")],
) -> StudyDocumentView:
    media = request.headers.get("content-type", "").partition(";")[0].lower().strip()
    allowed = {"text/plain": ".txt", "application/pdf": ".pdf"}
    if media not in allowed or not name.endswith(allowed[media]):
        raise AccountError(
            415, "unsupported_media", "Upload a .txt or .pdf with its matching type."
        )
    slots: asyncio.Semaphore = request.app.state.study_uploads
    if slots.locked():
        raise AccountError(429, "study_busy", "Document processing is busy. Try again later.")
    async with slots:
        data = bytearray()
        try:
            async with asyncio.timeout(12):
                async for chunk in request.stream():
                    if len(data) + len(chunk) > MAX_BYTES:
                        raise AccountError(
                            413, "document_too_large", "The maximum upload is 2 MiB."
                        )
                    data.extend(chunk)
        except TimeoutError:
            raise AccountError(408, "upload_timeout", "The upload timed out.") from None
        if not data or bool(data.startswith(b"%PDF-")) != (media == "application/pdf"):
            raise invalid_document()
        digest = hashlib.sha256(data).hexdigest()
        return await repository(request).accept(
            owner.learner_id,
            name,
            media,
            digest,
            bytes(data),
            command,
            request.app.state.study_max_attempts,
        )


@router.get("")
async def documents(request: Request, owner: Owner) -> tuple[StudyDocumentView, ...]:
    return await repository(request).list_documents(owner.learner_id)


@router.get("/{document}/pages/{number}")
async def page(document: UUID, number: int, request: Request, owner: Owner) -> StudyPage:
    return await repository(request).page(owner.learner_id, document, number)


@router.delete("/{document}", status_code=204)
async def delete(document: UUID, request: Request, owner: Owner) -> Response:
    await repository(request).delete(owner.learner_id, document)
    return Response(status_code=204)
