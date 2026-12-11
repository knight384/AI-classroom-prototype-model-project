"""Persistent study checklists with concurrent edit protection."""

from datetime import date, datetime, timedelta
from typing import Annotated, Literal
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

from pydantic import Field
from sqlalchemy import JSON, ForeignKey, delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from classroom.domain.lesson import DomainModel
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.exam_goals import ExamGoal, ExamGoalBody
from classroom.storage.models import Base
from classroom.storage.planning import (
    PlannedActivity,
    generate_preview,
    owned_active_goal,
)
from classroom.storage.repository import Repository, now

_STAGE = {"lesson": 0, "practice": 1, "remedial": 1, "final_review": 2}


class ChecklistTask(DomainModel):
    id: UUID
    activity: PlannedActivity
    day: date | None
    earliest: date
    completed_at: datetime | None = None


class ChecklistChange(DomainModel):
    checklist_id: UUID
    revision: Annotated[int, Field(ge=1)]


class CompletionChange(ChecklistChange):
    state: Literal["todo", "done"]


class DayChange(ChecklistChange):
    day: date


class ChecklistView(ChecklistChange):
    goal_revision: int
    today: date
    tasks: tuple[ChecklistTask, ...]


class ChecklistResult(DomainModel):
    checklist: ChecklistView | None


class StudyChecklist(Base):
    __tablename__ = "study_checklists"

    goal_id: Mapped[UUID] = mapped_column(ForeignKey("examination_goals.id"), primary_key=True)
    checklist_id: Mapped[UUID]
    goal_revision: Mapped[int]
    memory_epoch: Mapped[int]
    revision: Mapped[int]
    tasks: Mapped[list] = mapped_column(JSON)


async def withdraw_checklists(session: AsyncSession, owner: UUID) -> None:
    await session.execute(
        delete(StudyChecklist).where(
            StudyChecklist.goal_id.in_(select(ExamGoal.id).where(ExamGoal.owner_id == owner))
        )
    )


def eligible(row: StudyChecklist | None, goal_revision: int, epoch: int) -> bool:
    return row is not None and row.goal_revision == goal_revision and row.memory_epoch == epoch


def snapshot(row: StudyChecklist, today: date) -> ChecklistView:
    return ChecklistView(
        checklist_id=row.checklist_id,
        goal_revision=row.goal_revision,
        revision=row.revision,
        today=today,
        tasks=tuple(ChecklistTask.model_validate(item) for item in row.tasks),
    )


def tasks_to_json(tasks: list[ChecklistTask]) -> list[dict]:
    return [task.model_dump(mode="json") for task in tasks]


def fits(task: ChecklistTask, tasks: list[ChecklistTask], day: date, goal: ExamGoalBody) -> bool:
    if day < task.earliest or day >= goal.exam_date or day.weekday() not in goal.study_days:
        return False
    used = sum(item.activity.minutes for item in tasks if item.id != task.id and item.day == day)
    if used + task.activity.minutes > goal.daily_minutes:
        return False
    if task.activity.topic is None:
        return True
    stage = _STAGE[task.activity.kind]
    for item in tasks:
        if (
            item.activity.topic != task.activity.topic
            or item.completed_at is not None
            or item.id == task.id
        ):
            continue
        other = _STAGE[item.activity.kind]
        if other < stage and (item.day is None or item.day > day):
            return False
        if other > stage and item.day is not None and item.day < day:
            return False
    return True


def move_missed(tasks: list[ChecklistTask], goal: ExamGoalBody, today: date) -> list[ChecklistTask]:
    missed = {
        item.id
        for item in tasks
        if item.completed_at is None and (item.day is None or item.day < today)
    }
    moved = [item.model_copy(update={"day": None}) if item.id in missed else item for item in tasks]
    for index, task in enumerate(moved):
        if task.id not in missed:
            continue
        for offset in range(max(0, (goal.exam_date - today).days)):
            day = today + timedelta(days=offset)
            if fits(task, moved, day, goal):
                moved[index] = task.model_copy(update={"day": day})
                break
    return moved


class ChecklistRepository(Repository):
    async def get(self, owner: UUID, goal_id: UUID) -> ChecklistView | None:
        async with self._owned_write(owner) as (session, learner):
            saved = await owned_active_goal(session, learner, owner, goal_id)
            row = await session.get(StudyChecklist, goal_id)
            if not eligible(row, saved.revision, learner.memory_epoch):
                return None
            assert row is not None
            return snapshot(row, now().astimezone(ZoneInfo(saved.goal.timezone)).date())

    async def activate(self, owner: UUID, goal_id: UUID, goal_revision: int) -> ChecklistView:
        async with self._owned_write(owner) as (session, learner):
            saved = await owned_active_goal(session, learner, owner, goal_id)
            if goal_revision != saved.revision:
                raise StorageError(StorageCode.CONFLICT)
            row = await session.get(StudyChecklist, goal_id)
            today = now().astimezone(ZoneInfo(saved.goal.timezone)).date()
            if eligible(row, saved.revision, learner.memory_epoch):
                assert row is not None
                return snapshot(row, today)
            preview = await generate_preview(session, learner, owner, saved)
            tasks = [
                ChecklistTask(
                    id=uuid4(),
                    activity=activity,
                    day=day.day,
                    earliest=activity.not_before or today,
                )
                for day in preview.days
                for activity in day.activities
            ]
            tasks.extend(
                ChecklistTask(
                    id=uuid4(), activity=activity, day=None, earliest=activity.not_before or today
                )
                for activity in preview.unscheduled
            )
            if row is None:
                row = StudyChecklist(goal_id=goal_id)
                session.add(row)
            row.checklist_id = uuid4()
            row.goal_revision = saved.revision
            row.memory_epoch = learner.memory_epoch
            row.revision = 1
            row.tasks = tasks_to_json(tasks)
            return snapshot(row, today)

    async def update(
        self, owner: UUID, goal_id: UUID, command: ChecklistChange, task_id: UUID | None = None
    ) -> ChecklistView:
        async with self._owned_write(owner) as (session, learner):
            saved = await owned_active_goal(session, learner, owner, goal_id)
            row = await session.get(StudyChecklist, goal_id)
            if not eligible(row, saved.revision, learner.memory_epoch):
                raise StorageError(StorageCode.NOT_FOUND)
            assert row is not None
            if command.checklist_id != row.checklist_id or command.revision != row.revision:
                raise StorageError(StorageCode.CONFLICT)
            stamp = now()
            today = stamp.astimezone(ZoneInfo(saved.goal.timezone)).date()
            tasks = [ChecklistTask.model_validate(item) for item in row.tasks]
            if task_id is None:
                tasks = move_missed(tasks, saved.goal, today)
            else:
                index = next((i for i, task in enumerate(tasks) if task.id == task_id), None)
                if index is None:
                    raise StorageError(StorageCode.NOT_FOUND)
                task = tasks[index]
                if isinstance(command, CompletionChange):
                    completed = (task.completed_at or stamp) if command.state == "done" else None
                    tasks[index] = task.model_copy(update={"completed_at": completed})
                elif isinstance(command, DayChange):
                    if (
                        task.completed_at is not None
                        or command.day < today
                        or not fits(task, tasks, command.day, saved.goal)
                    ):
                        raise StorageError(StorageCode.CONFLICT)
                    tasks[index] = task.model_copy(update={"day": command.day})
            value = tasks_to_json(tasks)
            if row.tasks != value:
                row.revision += 1
                row.tasks = value
            return snapshot(row, today)
