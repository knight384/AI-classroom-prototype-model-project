from uuid import UUID

from fastapi import APIRouter, Request, Response

from classroom.http.classroom import Key, Owner
from classroom.storage.exam_goals import (
    ExamGoalBody,
    ExamGoalChange,
    ExamGoalRepository,
    ExamGoalView,
    GoalRevision,
)

router = APIRouter(prefix="/v1/study/exam-goals")


def goals(request: Request) -> ExamGoalRepository:
    return ExamGoalRepository(request.app.state.classroom_sessions)


@router.get("")
async def list_exam_goals(request: Request, owner: Owner) -> tuple[ExamGoalView, ...]:
    return await goals(request).list(owner.learner_id)


@router.post("", status_code=201)
async def create_exam_goal(
    request: Request, owner: Owner, key: Key, body: ExamGoalBody
) -> ExamGoalView:
    return await goals(request).create(owner.learner_id, key, body)


@router.post("/{identifier}/edit")
async def edit_exam_goal(
    identifier: UUID, request: Request, owner: Owner, body: ExamGoalChange
) -> ExamGoalView:
    row = await goals(request).change(owner.learner_id, identifier, body.revision, body.goal)
    assert row is not None
    return row


@router.post("/{identifier}/remove", status_code=204)
async def remove_exam_goal(
    identifier: UUID, request: Request, owner: Owner, body: GoalRevision
) -> Response:
    await goals(request).change(owner.learner_id, identifier, body.revision, None)
    return Response(status_code=204)
