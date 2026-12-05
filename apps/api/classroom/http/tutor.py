from uuid import UUID

from fastapi import APIRouter, Request, Response

from classroom.http.account import AccountError
from classroom.http.classroom import Key, Owner
from classroom.providers.contracts import ProviderError
from classroom.storage.tutor_jobs import TutorJobRepository
from classroom.tutor import TutorEvidenceError, TutorService
from classroom.tutor_contracts import (
    ConversationDetail,
    ConversationSummary,
    ConversationTitle,
    TutorJobView,
    TutorQuestion,
)

router = APIRouter(prefix="/v1/study/conversations")


def service(request: Request) -> TutorService:
    return TutorService(request.app.state.classroom_sessions)


@router.post("", status_code=201)
async def create(body: ConversationTitle, request: Request, owner: Owner) -> ConversationSummary:
    return await service(request).create(owner.learner_id, body.title)


@router.get("")
async def conversations(request: Request, owner: Owner) -> tuple[ConversationSummary, ...]:
    return await service(request).list_conversations(owner.learner_id)


@router.get("/{identifier}")
async def conversation(identifier: UUID, request: Request, owner: Owner) -> ConversationDetail:
    result, _ = await service(request).snapshot(owner.learner_id, identifier)
    return result


@router.post("/{identifier}/title")
async def title(
    identifier: UUID,
    body: ConversationTitle,
    request: Request,
    owner: Owner,
) -> ConversationSummary:
    return await service(request).change_title(owner.learner_id, identifier, body.title)


@router.post("/{identifier}/turns")
async def ask(
    identifier: UUID,
    body: TutorQuestion,
    request: Request,
    owner: Owner,
    key: Key,
) -> ConversationDetail:
    slots = request.app.state.tutor_slots
    if slots.locked():
        raise AccountError(429, "tutor_busy", "The tutor is busy. Try again shortly.")
    try:
        async with slots:
            return await service(request).ask(
                owner.learner_id, identifier, key, body, request.app.state.tutor_provider
            )
    except (ProviderError, TimeoutError):
        raise AccountError(
            503, "tutor_unavailable", "The tutor could not answer right now."
        ) from None
    except TutorEvidenceError:
        raise AccountError(
            502, "tutor_invalid_evidence", "The tutor returned unverifiable citations."
        ) from None


@router.post("/{identifier}/turn-jobs", status_code=202)
async def accept_turn(
    identifier: UUID,
    body: TutorQuestion,
    request: Request,
    owner: Owner,
    key: Key,
) -> TutorJobView:
    settings = request.app.state.study_settings
    return await TutorJobRepository(request.app.state.classroom_sessions).accept(
        owner.learner_id,
        identifier,
        key,
        body,
        settings.worker_max_attempts,
        max_receipts=settings.study_owner_max_generation_receipts,
    )


@router.get("/{identifier}/turn-jobs")
async def pending_turns(
    identifier: UUID, request: Request, owner: Owner
) -> tuple[TutorJobView, ...]:
    return await TutorJobRepository(request.app.state.classroom_sessions).pending(
        owner.learner_id,
        identifier,
    )


@router.get("/{identifier}/turn-jobs/{job}")
async def read_turn_job(
    identifier: UUID, job: UUID, request: Request, owner: Owner
) -> TutorJobView:
    return await TutorJobRepository(request.app.state.classroom_sessions).status(
        owner.learner_id,
        identifier,
        job,
    )


@router.delete("/{identifier}", status_code=204)
async def delete(identifier: UUID, request: Request, owner: Owner) -> Response:
    await service(request).delete(owner.learner_id, identifier)
    return Response(status_code=204)
