from uuid import UUID

from fastapi import APIRouter, Request

from classroom.http.classroom import Key, Owner
from classroom.storage import mock_exams
from classroom.storage.mock_exams import (
    ExamSetup,
    MockAnswerCommand,
    MockExamBrief,
    MockExamRepository,
    MockExamView,
    TimingPolicy,
)

router = APIRouter(prefix="/v1/study/mock-exams")


def exams(request: Request) -> MockExamRepository:
    return MockExamRepository(request.app.state.classroom_sessions)


@router.get("")
async def list_mock_exams(request: Request, owner: Owner) -> tuple[MockExamBrief, ...]:
    return await exams(request).list(owner.learner_id)


@router.post("", status_code=201)
async def start_mock_exam(
    request: Request, owner: Owner, key: Key, body: ExamSetup
) -> MockExamView:
    return await exams(request).start(owner.learner_id, key, body)


@router.get("/timing")
async def timing_policy(owner: Owner) -> TimingPolicy:
    return mock_exams.TIMING_POLICY


@router.get("/{identifier}")
async def get_mock_exam(identifier: UUID, request: Request, owner: Owner) -> MockExamView:
    return await exams(request).get(owner.learner_id, identifier)


@router.post("/{identifier}/answers")
async def save_mock_answers(
    identifier: UUID,
    request: Request,
    owner: Owner,
    body: MockAnswerCommand,
) -> MockExamView:
    return await exams(request).record(owner.learner_id, identifier, body)


@router.post("/{identifier}/submit")
async def submit_mock_exam(
    identifier: UUID,
    request: Request,
    owner: Owner,
    key: Key,
    body: MockAnswerCommand,
) -> MockExamView:
    return await exams(request).record(owner.learner_id, identifier, body, key)
