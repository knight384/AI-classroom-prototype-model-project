from uuid import UUID

from fastapi import APIRouter, Request, Response

from classroom.http.classroom import Key, Owner
from classroom.storage.checklists import (
    ChecklistChange,
    ChecklistRepository,
    ChecklistResult,
    ChecklistView,
    CompletionChange,
    DayChange,
)
from classroom.storage.exam_goals import (
    ExamGoalBody,
    ExamGoalChange,
    ExamGoalRepository,
    ExamGoalView,
    GoalRevision,
)
from classroom.storage.planning import PlanningRepository, StudyPlanPreview

router = APIRouter(prefix="/v1/study/exam-goals")


def goals(request: Request) -> ExamGoalRepository:
    return ExamGoalRepository(request.app.state.classroom_sessions)


@router.get("")
async def list_exam_goals(request: Request, owner: Owner) -> tuple[ExamGoalView, ...]:
    return await goals(request).list(owner.learner_id)


@router.get("/{identifier}/plan")
async def preview_study_plan(
    identifier: UUID,
    request: Request,
    owner: Owner,
) -> StudyPlanPreview:
    planner = PlanningRepository(request.app.state.classroom_sessions)
    return await planner.preview(owner.learner_id, identifier)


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


def checklists(request: Request) -> ChecklistRepository:
    return ChecklistRepository(request.app.state.classroom_sessions)


@router.get("/{identifier}/checklist")
async def get_study_checklist(identifier: UUID, request: Request, owner: Owner) -> ChecklistResult:
    found = await checklists(request).get(owner.learner_id, identifier)
    return ChecklistResult(checklist=found)


@router.post("/{identifier}/checklist")
async def activate_study_checklist(
    identifier: UUID,
    request: Request,
    owner: Owner,
    body: GoalRevision,
) -> ChecklistView:
    return await checklists(request).activate(owner.learner_id, identifier, body.revision)


@router.post("/{identifier}/checklist/{task}/complete")
async def complete_study_task(
    identifier: UUID,
    task: UUID,
    request: Request,
    owner: Owner,
    body: CompletionChange,
) -> ChecklistView:
    return await checklists(request).update(owner.learner_id, identifier, body, task)


@router.post("/{identifier}/checklist/{task}/move")
async def move_study_task(
    identifier: UUID,
    task: UUID,
    request: Request,
    owner: Owner,
    body: DayChange,
) -> ChecklistView:
    return await checklists(request).update(owner.learner_id, identifier, body, task)


@router.post("/{identifier}/checklist/reschedule")
async def reschedule_missed(
    identifier: UUID,
    request: Request,
    owner: Owner,
    body: ChecklistChange,
) -> ChecklistView:
    return await checklists(request).update(owner.learner_id, identifier, body)
