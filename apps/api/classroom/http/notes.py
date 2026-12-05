from uuid import UUID

from fastapi import APIRouter, Request, Response

from classroom.http.account import AccountError
from classroom.http.classroom import Key, Owner
from classroom.note_contracts import NoteEdit, NoteExport, NoteSource, NoteSummary, NoteView
from classroom.notes import NoteService, export_text
from classroom.providers.contracts import ProviderError
from classroom.storage.note_jobs import NoteJobRepository
from classroom.tutor import TutorEvidenceError
from classroom.tutor_contracts import TutorJobView

router = APIRouter(prefix="/v1/study/notes")


def service(request: Request) -> NoteService:
    return NoteService(request.app.state.classroom_sessions)


@router.post("")
async def generate(body: NoteSource, request: Request, owner: Owner, key: Key) -> NoteView:
    slots = request.app.state.tutor_slots
    if slots.locked():
        raise AccountError(429, "note_busy", "Generation is busy. Try again shortly.")
    try:
        async with slots:
            return await service(request).generate(
                owner.learner_id,
                key,
                body,
                request.app.state.tutor_provider,
                request.app.state.classroom_reads,
            )
    except (ProviderError, TimeoutError):
        raise AccountError(503, "note_unavailable", "The note could not be generated.") from None
    except TutorEvidenceError:
        raise AccountError(
            502, "note_invalid_evidence", "The note has unverifiable citations."
        ) from None


@router.get("")
async def notes(request: Request, owner: Owner) -> tuple[NoteSummary, ...]:
    return await service(request).list_notes(owner.learner_id)


@router.post("/generation-jobs", status_code=202)
async def schedule(body: NoteSource, request: Request, owner: Owner, key: Key) -> TutorJobView:
    settings = request.app.state.study_settings
    return await NoteJobRepository(request.app.state.classroom_sessions).accept(
        owner.learner_id,
        key,
        body,
        settings.worker_max_attempts,
        max_receipts=settings.study_owner_max_generation_receipts,
    )


@router.get("/generation-jobs")
async def pending(request: Request, owner: Owner) -> tuple[TutorJobView, ...]:
    return await NoteJobRepository(request.app.state.classroom_sessions).pending(owner.learner_id)


@router.get("/generation-jobs/{job}")
async def status(job: UUID, request: Request, owner: Owner) -> TutorJobView:
    return await NoteJobRepository(request.app.state.classroom_sessions).status(
        owner.learner_id, job
    )


@router.delete("/generation-jobs/{job}", status_code=204)
async def cancel(job: UUID, request: Request, owner: Owner) -> Response:
    await NoteJobRepository(request.app.state.classroom_sessions).cancel(owner.learner_id, job)
    return Response(status_code=204)


@router.get("/{identifier}")
async def note(identifier: UUID, request: Request, owner: Owner) -> NoteView:
    return await service(request).read(owner.learner_id, identifier)


@router.post("/{identifier}")
async def edit(identifier: UUID, body: NoteEdit, request: Request, owner: Owner) -> NoteView:
    return await service(request).edit(owner.learner_id, identifier, body)


@router.get("/{identifier}/export")
async def export(identifier: UUID, request: Request, owner: Owner) -> NoteExport:
    return NoteExport(text=export_text(await service(request).read(owner.learner_id, identifier)))


@router.delete("/{identifier}", status_code=204)
async def delete(identifier: UUID, request: Request, owner: Owner) -> Response:
    await service(request).delete(owner.learner_id, identifier)
    return Response(status_code=204)
