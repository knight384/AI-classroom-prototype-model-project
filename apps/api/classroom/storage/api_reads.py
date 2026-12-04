"""Database-only projections for the authenticated classroom interface."""

from uuid import UUID, uuid4

from sqlalchemy import and_, case, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from classroom.api_contracts import (
    DoubtView,
    LessonContent,
    LessonDetail,
    LessonState,
    LessonSummary,
    MemoryItem,
    OptionView,
    Page,
    QuestionResult,
    QuestionView,
    ScoreView,
)
from classroom.api_signing import GATE_LIFETIME, ClassroomSigner
from classroom.job_contracts import JobError, JobKind, JobState
from classroom.storage.assessment import _stored_assessment, _submission
from classroom.storage.models import Assessment, Job, Lesson, Observation, Quiz
from classroom.storage.repository import Repository, as_utc, now, owned_lesson
from classroom.workflow.contracts import LearnerLesson


def retryable(job: Job | None) -> bool:
    return bool(job and job.state == JobState.FAILED and job.failure == "attempts_exhausted")


def _state(lesson: Lesson, job: Job | None, quiz: Quiz | None) -> LessonState:
    match lesson.status:
        case "invalidated":
            return "expired"
        case "completed":
            return "completed"
        case "published":
            if quiz and quiz.gate_expires_at and as_utc(quiz.gate_expires_at) <= now():
                return "expired"
            return "awaiting_answers"
    if job is None or job.state in (JobState.FAILED, JobState.RECOVERY_REQUIRED):
        return "failed"
    if lesson.status == "submitted":
        return "scoring"
    return "generating" if job and job.state == JobState.RUNNING else "queued"


def _summary(lesson: Lesson, job: Job | None, quiz: Quiz | None) -> LessonSummary:
    return LessonSummary(
        lesson_id=lesson.id,
        topic_id=lesson.topic_id,
        created_at=as_utc(lesson.created_at),
        status=_state(lesson, job, quiz),
    )


def _content(quiz: Quiz | None) -> LessonContent | None:
    if quiz is None or not quiz.learner_content:
        return None
    view = LearnerLesson.model_validate(quiz.learner_content)
    if view.explanation is None or view.quiz is None:
        return None
    replies = {item.doubt_id: item.answer for item in view.doubt_responses}
    return LessonContent(
        explanation=view.explanation.text,
        doubts=tuple(
            DoubtView(question=item.text, reply=replies.get(item.id)) for item in view.doubts
        ),
        questions=tuple(
            QuestionView(
                question_id=item.id,
                prompt=item.stem,
                options=tuple(
                    OptionView(choice=option.id, label=option.text) for option in item.options
                ),
            )
            for item in view.quiz.questions
        ),
        personalized=bool(view.adaptation and view.adaptation.personalized),
        includes_targeted_retest=bool(view.adaptation and view.adaptation.includes_targeted_retest),
    )


async def _score(session: AsyncSession, lesson: Lesson) -> tuple[UUID | None, ScoreView | None]:
    submission = await _submission(session, lesson)
    if submission is None:
        return None, None
    record = await session.get(Assessment, submission.id)
    if record is None:
        return submission.id, None
    fields = dict(
        correct_count=record.correct_count,
        total_count=record.total_count,
        feedback_status=record.feedback_status,
    )
    if lesson.status != "completed":
        return submission.id, ScoreView(**fields)
    stored = await _stored_assessment(session, lesson, submission, record)
    feedback = {item.evidence.question_id: item for item in stored.observations}
    questions = []
    for item in stored.score.results:
        note = feedback.get(item.question_id)
        questions.append(
            QuestionResult(
                question_id=item.question_id,
                selected_choice=item.selected_option.id,
                correct_choice=item.correct_option.id,
                is_correct=item.is_correct,
                possible_misconception=note.possible_misconception if note else None,
                correction=note.correction if note else None,
            )
        )
    return submission.id, ScoreView(
        **fields,
        questions=tuple(questions),
        observation_resolved=stored.retest.observation_resolved if stored.retest else None,
    )


async def current_job(session: AsyncSession, lesson: Lesson) -> Job | None:
    kind = JobKind.RESUME if lesson.status == "submitted" else JobKind.PREPARE
    return await session.scalar(
        select(Job).where(
            Job.owner_id == lesson.owner_id, Job.lesson_id == lesson.id, Job.kind == kind
        )
    )


class ClassroomReads(Repository):
    def __init__(self, sessions, signer: ClassroomSigner):
        super().__init__(sessions)
        self.signer = signer

    async def detail(self, owner: UUID, lesson_id: UUID) -> LessonDetail:
        # Serialize with epoch clearing and gate issuance for migrated quizzes.
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise JobError("inactive_account")
            lesson = await owned_lesson(session, owner, lesson_id)
            quiz = await session.get(Quiz, lesson.id)
            job = await current_job(session, lesson)
            summary = _summary(lesson, job, quiz)
            data = summary.model_dump()
            state = summary.status
            if state in ("queued", "generating", "scoring"):
                data.update(stage=state, poll_after_seconds=2)
            if state == "expired":
                data["reason"] = "stale_epoch" if lesson.status == "invalidated" else "gate_expired"
                data["action"] = "start_new_lesson"
            if state == "failed":
                data.update(
                    reason="recovery_required"
                    if job is None or job.state == JobState.RECOVERY_REQUIRED
                    else (job.failure or "worker_failure"),
                    retry_allowed=retryable(job),
                    stage="scoring" if lesson.status == "submitted" else "generating",
                )
            if state in ("awaiting_answers", "completed"):
                data["content"] = _content(quiz)
            if state == "awaiting_answers" and quiz is not None:
                if quiz.gate_id is None or quiz.gate_expires_at is None:
                    quiz.gate_id, quiz.gate_expires_at = uuid4(), now() + GATE_LIFETIME
                expiry = as_utc(quiz.gate_expires_at)
                data.update(
                    gate_token=self.signer.gate(owner, lesson.id, quiz.gate_id, expiry),
                    gate_expires_at=expiry,
                )
            if lesson.status in ("submitted", "completed"):
                submission_id, score = await _score(session, lesson)
                if state == "failed" and score is not None and score.feedback_status == "pending":
                    score = score.model_copy(update={"feedback_status": "unavailable"})
                data["submission_id"], data["score"] = submission_id, score
            return LessonDetail(**data)

    async def history(self, owner: UUID, limit: int, cursor: str | None) -> Page[LessonSummary]:
        position = self.signer.read_cursor(cursor, "history", owner)
        async with self._read() as session:
            kind = case((Lesson.status == "submitted", JobKind.RESUME), else_=JobKind.PREPARE)
            query = (
                select(Lesson, Job, Quiz)
                .outerjoin(
                    Job,
                    and_(Job.lesson_id == Lesson.id, Job.owner_id == owner, Job.kind == kind),
                )
                .outerjoin(
                    Quiz,
                    and_(Quiz.lesson_id == Lesson.id, Quiz.owner_id == owner),
                )
                .where(Lesson.owner_id == owner)
            )
            if position is not None:
                stamp, tie = position
                query = query.where(
                    or_(
                        Lesson.created_at < stamp, and_(Lesson.created_at == stamp, Lesson.id < tie)
                    )
                )
            rows = (
                await session.execute(
                    query.order_by(Lesson.created_at.desc(), Lesson.id.desc()).limit(limit + 1)
                )
            ).all()
            items = tuple(_summary(*row) for row in rows[:limit])
            next_cursor = None
            if len(rows) > limit:
                last = items[-1]
                next_cursor = self.signer.cursor("history", owner, last.created_at, last.lesson_id)
            return Page(items=items, next_cursor=next_cursor)

    async def memory(self, owner: UUID, limit: int, cursor: str | None) -> Page[MemoryItem]:
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise JobError("inactive_account")
            epoch = learner.memory_epoch
            position = self.signer.read_cursor(cursor, "memory", owner, epoch)
            query = select(Observation).where(
                Observation.owner_id == owner,
                Observation.memory_epoch == epoch,
            )
            if position is not None:
                stamp, tie = position
                query = query.where(
                    or_(
                        Observation.created_at < stamp,
                        and_(Observation.created_at == stamp, Observation.id < tie),
                    )
                )
            rows = (
                await session.scalars(
                    query.order_by(Observation.created_at.desc(), Observation.id.desc()).limit(
                        limit + 1
                    )
                )
            ).all()
            selected = rows[:limit]
            next_cursor = None
            if len(rows) > limit:
                last = selected[-1]
                next_cursor = self.signer.cursor(
                    "memory", owner, as_utc(last.created_at), last.id, epoch
                )
            return Page(
                items=tuple(
                    MemoryItem(
                        concept_id=item.concept_id,
                        tentative_note=item.note,
                        status=item.status,
                        observed_at=as_utc(item.created_at),
                        resolved_at=as_utc(item.resolved_at) if item.resolved_at else None,
                    )
                    for item in selected
                ),
                next_cursor=next_cursor,
            )
