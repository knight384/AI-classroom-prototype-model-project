"""Build a deterministic plan from the learner's current classroom evidence."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Literal
from uuid import UUID
from zoneinfo import ZoneInfo

from pydantic import Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from classroom.adaptive.catalog import MVP_CURRICULUM
from classroom.domain.lesson import DomainModel
from classroom.storage.card_reviews import FlashcardReview, newest
from classroom.storage.cards import ManualCard
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.decks import FlashcardDeck
from classroom.storage.exam_goals import ExamGoal, ExamGoalBody, ExamGoalView, view
from classroom.storage.models import Assessment, Learner, Lesson, Observation
from classroom.storage.repository import Repository, as_utc, now

FLASHCARD_WINDOW_DAYS = 14
TaskKind = Literal["lesson", "practice", "remedial", "flashcards", "final_review"]


class PlannedActivity(DomainModel):
    kind: TaskKind
    minutes: int
    topic: str | None = None
    cards: int | None = None
    not_before: date | None = None


class PlanDay(DomainModel):
    day: date
    activities: tuple[PlannedActivity, ...]


class StudyPlanPreview(DomainModel):
    goal_revision: int
    available_minutes: int
    scheduled_minutes: int
    days: tuple[PlanDay, ...]
    unscheduled: tuple[PlannedActivity, ...]
    flashcard_window_days: int = Field(default=FLASHCARD_WINDOW_DAYS)


@dataclass(frozen=True)
class TopicEvidence:
    completed: bool
    latest_has_mistake: bool
    unresolved: int


def plan(
    goal: ExamGoalBody,
    revision: int,
    today: date,
    evidence: dict[str, TopicEvidence],
    reviews: Counter[date],
) -> StudyPlanPreview:
    calendar = [
        day
        for offset in range(max(0, (goal.exam_date - today).days))
        if (day := today + timedelta(days=offset)).weekday() in goal.study_days
    ]
    free = dict.fromkeys(calendar, goal.daily_minutes)
    days: dict[date, list[PlannedActivity]] = defaultdict(list)
    unscheduled = []

    def schedule(task: PlannedActivity, earliest: date = today, final: bool = False) -> date | None:
        order = reversed(calendar) if final else calendar
        for day in order:
            if day >= earliest and free[day] >= task.minutes:
                days[day].append(task)
                free[day] -= task.minutes
                return day
        unscheduled.append(task)
        return None

    for due_day, count in sorted(reviews.items()):
        # Keep each chunk short enough for a minimum-length study session.
        for offset in range(0, count, 5):
            cards = min(5, count - offset)
            schedule(
                PlannedActivity(
                    kind="flashcards", cards=cards, minutes=2 * cards, not_before=due_day
                ),
                due_day,
            )

    priority = {topic: index for index, topic in enumerate(goal.priority_topics)}
    topics = sorted(
        goal.topics,
        key=lambda topic: (
            priority.get(topic, len(priority)),
            -evidence[topic].unresolved,
            not evidence[topic].latest_has_mistake,
            topic,
        ),
    )
    ready = {}
    for topic in topics:
        current = evidence[topic]
        earliest = today
        if not current.completed:
            task = PlannedActivity(kind="lesson", minutes=15, topic=topic)
            earliest = schedule(task) or goal.exam_date
        if current.unresolved or current.latest_has_mistake or not current.completed:
            activity = (
                "remedial" if current.unresolved or current.latest_has_mistake else "practice"
            )
            earliest = (
                schedule(PlannedActivity(kind=activity, minutes=15, topic=topic), earliest)
                or goal.exam_date
            )
        ready[topic] = earliest
    for topic in topics:
        schedule(
            PlannedActivity(kind="final_review", minutes=10, topic=topic), ready[topic], final=True
        )

    minutes = len(calendar) * goal.daily_minutes
    return StudyPlanPreview(
        goal_revision=revision,
        available_minutes=minutes,
        scheduled_minutes=minutes - sum(free.values()),
        days=tuple(
            PlanDay(day=day, activities=tuple(tasks)) for day, tasks in sorted(days.items())
        ),
        unscheduled=tuple(unscheduled),
    )


async def owned_active_goal(
    session: AsyncSession,
    learner: Learner,
    owner: UUID,
    identifier: UUID,
) -> ExamGoalView:
    if learner.account_status != "active":
        raise StorageError(StorageCode.NOT_FOUND)
    row = await session.scalar(
        select(ExamGoal).where(
            ExamGoal.owner_id == owner,
            ExamGoal.id == identifier,
            ExamGoal.goal.is_not(None),
        )
    )
    if row is None:
        raise StorageError(StorageCode.NOT_FOUND)
    return view(row)


async def generate_preview(
    session: AsyncSession,
    learner: Learner,
    owner: UUID,
    saved: ExamGoalView,
) -> StudyPlanPreview:
    zone = ZoneInfo(saved.goal.timezone)
    today = now().astimezone(zone).date()
    counts = await session.execute(
        select(Observation.concept_id, func.count())
        .where(
            Observation.owner_id == owner,
            Observation.memory_epoch == learner.memory_epoch,
            Observation.status == "unresolved",
        )
        .group_by(Observation.concept_id)
    )
    unresolved = dict(counts.all())
    evidence = {}
    for topic in saved.goal.topics:
        latest = (
            await session.execute(
                select(Assessment.correct_count, Assessment.total_count, Lesson.memory_epoch)
                .join(Lesson, Lesson.id == Assessment.lesson_id)
                .where(
                    Assessment.owner_id == owner,
                    Lesson.owner_id == owner,
                    Lesson.topic_id == topic,
                    Lesson.status == "completed",
                )
                .order_by(Assessment.graded_at.desc(), Assessment.submission_id.desc())
                .limit(1)
            )
        ).one_or_none()
        _, focus, _ = MVP_CURRICULUM.topic(topic)
        evidence[topic] = TopicEvidence(
            completed=latest is not None,
            latest_has_mistake=bool(
                latest
                and latest.memory_epoch == learner.memory_epoch
                and latest.correct_count < latest.total_count
            ),
            unresolved=sum(unresolved.get(concept, 0) for concept in focus),
        )
    latest = (
        newest(ManualCard.id, ManualCard.revision)
        .with_only_columns(FlashcardReview.id)
        .correlate(ManualCard)
        .scalar_subquery()
    )
    due = await session.scalars(
        select(FlashcardReview.due)
        .select_from(ManualCard)
        .join(FlashcardDeck, FlashcardDeck.id == ManualCard.deck_id)
        .join(FlashcardReview, FlashcardReview.id == latest)
        .where(
            FlashcardDeck.owner_id == owner,
            FlashcardDeck.title.is_not(None),
            ManualCard.content.is_not(None),
        )
    )
    end = min(saved.goal.exam_date, today + timedelta(days=FLASHCARD_WINDOW_DAYS))
    reviews = Counter(
        max(today, day) for stamp in due if (day := as_utc(stamp).astimezone(zone).date()) < end
    )
    return plan(saved.goal, saved.revision, today, evidence, reviews)


class PlanningRepository(Repository):
    async def preview(self, owner: UUID, identifier: UUID) -> StudyPlanPreview:
        async with self._owned_write(owner) as (session, learner):
            goal = await owned_active_goal(session, learner, owner, identifier)
            return await generate_preview(session, learner, owner, goal)
