from uuid import UUID

from fastapi import APIRouter, Request, Response

from classroom.domain.lesson import DomainModel
from classroom.http.classroom import Key, Owner
from classroom.storage.visuals import SavedVisualSummary, SavedVisualView, VisualRepository
from classroom.storyboard import VisualStoryboard, storyboard
from classroom.tutor_contracts import TutorJobView
from classroom.visual_contracts import Label, ReviewedVisual
from classroom.visual_generation import VisualSource
from classroom.visuals import reviewed_visual

router = APIRouter(prefix="/v1/study")


class SaveReviewedVisual(DomainModel):
    topic_id: Label


def repository(request: Request) -> VisualRepository:
    return VisualRepository(request.app.state.classroom_sessions)


@router.get("/visuals/{topic_id}")
async def reviewed_scene(topic_id: str, owner: Owner) -> ReviewedVisual:
    return reviewed_visual(topic_id)


@router.post("/saved-visuals", status_code=201)
async def save_scene(
    body: SaveReviewedVisual, request: Request, owner: Owner, key: Key
) -> SavedVisualView:
    return await repository(request).save(owner.learner_id, key, body.topic_id)


@router.get("/saved-visuals")
async def saved_scenes(request: Request, owner: Owner) -> tuple[SavedVisualSummary, ...]:
    return await repository(request).list(owner.learner_id)


@router.get("/saved-visuals/{identifier}")
async def saved_scene(identifier: UUID, request: Request, owner: Owner) -> SavedVisualView:
    return await repository(request).read(owner.learner_id, identifier)


@router.get("/saved-visuals/{identifier}/storyboard")
async def visual_storyboard(identifier: UUID, request: Request, owner: Owner) -> VisualStoryboard:
    scene = await repository(request).read(owner.learner_id, identifier)
    return storyboard(scene.scene)


@router.delete("/saved-visuals/{identifier}", status_code=204)
async def delete_scene(identifier: UUID, request: Request, owner: Owner) -> Response:
    await repository(request).delete(owner.learner_id, identifier)
    return Response(status_code=204)


@router.post("/visual-jobs", status_code=202)
async def schedule_visual(
    body: VisualSource,
    request: Request,
    owner: Owner,
    key: Key,
) -> TutorJobView:
    return await repository(request).accept(
        owner.learner_id,
        key,
        body,
        request.app.state.study_settings.worker_max_attempts,
    )


@router.get("/visual-jobs")
async def pending_visuals(request: Request, owner: Owner) -> tuple[TutorJobView, ...]:
    return await repository(request).pending(owner.learner_id)


@router.get("/visual-jobs/{identifier}")
async def visual_status(identifier: UUID, request: Request, owner: Owner) -> TutorJobView:
    return await repository(request).status(owner.learner_id, identifier)
