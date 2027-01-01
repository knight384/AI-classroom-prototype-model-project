from hashlib import sha256
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, Request, Response

from classroom.adaptive.catalog import MVP_CURRICULUM
from classroom.api_contracts import (
    CleanupView,
    ClearAck,
    CreateLesson,
    LessonAck,
    LessonDetail,
    LessonSummary,
    MemoryItem,
    Page,
    SubmissionAck,
    SubmissionBody,
    TopicView,
)
from classroom.auth import Principal
from classroom.domain.assessment import StudentAnswer
from classroom.http.account import AccountError, authenticated_principal, me
from classroom.job_contracts import JobError, JobKind, JobState
from classroom.storage.api_reads import ClassroomReads
from classroom.storage.commands import ClassroomCommands
from classroom.storage.preferences import PreferenceRepository, PreferenceUpdate, PreferenceView

router = APIRouter(prefix="/v1")
_ACCEPTED = {
    202: {
        "headers": {
            "Location": {"schema": {"type": "string"}, "description": "Relative polling URL"},
            "Retry-After": {
                "schema": {"type": "integer"},
                "description": "Suggested polling delay in seconds",
            },
        }
    }
}
_DESCRIPTIONS = {
    "electric-circuits": "Explore current and potential difference in simple circuits.",
    "ohms-law": "Connect voltage, current and resistance at constant temperature.",
    "electric-power": "Relate power to voltage and current in electrical devices.",
    "light-reflection": "Study how light changes direction when it reflects.",
}


async def active_principal(
    request: Request, principal: Annotated[Principal, Depends(authenticated_principal)]
) -> Principal:
    await me(request, principal)
    return principal


Owner = Annotated[Principal, Depends(active_principal)]
Key = Annotated[str, Header(alias="Idempotency-Key", pattern=r"^[A-Za-z0-9_.:-]{1,128}$")]
Limit = Annotated[int, Query(ge=1, le=50)]
Cursor = Annotated[str | None, Query(max_length=512)]


def commands(request: Request) -> ClassroomCommands:
    return request.app.state.commands


def reads(request: Request) -> ClassroomReads:
    service = request.app.state.classroom_reads
    if service is None:
        raise AccountError(503, "classroom_unavailable", "Classroom signing is unavailable.")
    return service


def accept(response: Response, location: str) -> None:
    response.headers["Location"] = location
    response.headers["Retry-After"] = "2"


@router.get("/topics")
async def topics(_owner: Owner) -> tuple[TopicView, ...]:
    return tuple(
        TopicView(
            id=entry.id,
            label=entry.title,
            description=_DESCRIPTIONS[entry.id],
            curriculum_version=MVP_CURRICULUM.version,
            focus_concepts=entry.focus,
        )
        for entry in MVP_CURRICULUM.topics
    )


@router.post("/lessons", status_code=202, responses=_ACCEPTED)
async def create_lesson(
    body: CreateLesson, request: Request, response: Response, owner: Owner, key: Key
) -> LessonAck:
    reads(request)
    receipt = await commands(request).prepare(owner, body.topic_id, key)
    assert receipt.lesson_id is not None
    accept(response, f"/v1/lessons/{receipt.lesson_id}")
    return LessonAck(lesson_id=receipt.lesson_id, status="queued")


@router.get("/lessons")
async def history(
    request: Request, owner: Owner, limit: Limit = 20, cursor: Cursor = None
) -> Page[LessonSummary]:
    return await reads(request).history(owner.learner_id, limit, cursor)


@router.get("/lessons/{id}", response_model_exclude_none=True)
async def lesson(id: UUID, request: Request, response: Response, owner: Owner) -> LessonDetail:
    result = await reads(request).detail(owner.learner_id, id)
    if result.poll_after_seconds:
        response.headers["Retry-After"] = str(result.poll_after_seconds)
    return result


@router.post("/lessons/{id}/submission", status_code=202, responses=_ACCEPTED)
async def submit(
    id: UUID, body: SubmissionBody, request: Request, response: Response, owner: Owner, key: Key
) -> SubmissionAck:
    answers = tuple(
        StudentAnswer(question_id=a.question_id, selected_option_id=a.choice) for a in body.answers
    )
    receipt = await commands(request).submit_gated(
        owner, id, answers, key, body.gate_token, reads(request).signer
    )
    assert receipt.submission_id is not None
    accept(response, f"/v1/lessons/{id}")
    return SubmissionAck(lesson_id=id, submission_id=receipt.submission_id)


@router.post("/lessons/{id}/retry", status_code=202, responses=_ACCEPTED)
async def retry(
    id: UUID, request: Request, response: Response, owner: Owner, key: Key
) -> LessonAck:
    reads(request)
    receipt = await commands(request).retry(owner, id, key)
    accept(response, f"/v1/lessons/{id}")
    return LessonAck(lesson_id=id, status="scoring" if receipt.submission_id else "queued")


@router.get("/me/memory")
async def memory(
    request: Request, owner: Owner, limit: Limit = 20, cursor: Cursor = None
) -> Page[MemoryItem]:
    return await reads(request).memory(owner.learner_id, limit, cursor)


@router.delete("/me/memory", status_code=202, responses=_ACCEPTED)
async def clear(request: Request, response: Response, owner: Owner, key: Key) -> ClearAck:
    receipt = await commands(request).clear_memory(owner, key)
    accept(response, f"/v1/me/memory/operations/{receipt.job_id}")
    return ClearAck(operation_id=receipt.job_id)


@router.get("/me/memory/operations/{id}")
async def cleanup(id: UUID, request: Request, response: Response, owner: Owner) -> CleanupView:
    job = await request.app.state.jobs.status(owner.learner_id, id)
    if job.kind != JobKind.CLEANUP:
        raise JobError("not_found")
    if job.state == JobState.SUCCEEDED:
        return CleanupView(operation_id=id, status="complete")
    if job.state in (JobState.FAILED, JobState.RECOVERY_REQUIRED):
        return CleanupView(operation_id=id, status="needs_retry")
    response.headers["Retry-After"] = "2"
    return CleanupView(operation_id=id, status="pending")


Scope = Annotated[str, Header(alias="X-Preference-Scope", pattern="^[a-f0-9]{64}$")]


def preferences(
    request: Request, owner: Principal, scope: str, response: Response
) -> PreferenceRepository:
    # Stale tab guard only. The verified bearer always determines the row.
    if scope != sha256(str(owner.learner_id).encode()).hexdigest():
        raise AccountError(403, "session_changed", "Sign in again.")
    response.headers["Cache-Control"] = "private, no-store"
    return PreferenceRepository(request.app.state.classroom_sessions)


@router.get("/me/preferences")
async def read_preferences(
    request: Request, response: Response, owner: Owner, scope: Scope
) -> PreferenceView:
    return await preferences(request, owner, scope, response).get(owner.learner_id)


@router.post("/me/preferences")
async def save_preferences(
    request: Request,
    response: Response,
    owner: Owner,
    scope: Scope,
    key: Key,
    body: PreferenceUpdate,
) -> PreferenceView:
    return await preferences(request, owner, scope, response).save(owner.learner_id, body, key)
