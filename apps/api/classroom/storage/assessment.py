import hashlib
import json
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from classroom.agents.contracts import AgentExecutionMetadata
from classroom.api_signing import GATE_LIFETIME
from classroom.domain.assessment import (
    InternalQuiz,
    LearnerQuestion,
    MisconceptionObservation,
    QuizQuestion,
    StudentAnswer,
    SubmissionError,
    grade_quiz,
    validate_submission,
)
from classroom.domain.lesson import StudentLearningContext
from classroom.storage.adaptation import (
    adaptive_target,
    bind_adaptive_target,
    resolve_adaptive_retest,
    retest_outcome,
    validate_recalled_evidence,
)
from classroom.storage.catalog import reviewed_topic
from classroom.storage.contracts import (
    AcceptedSubmission,
    LessonHistoryEntry,
    LessonRecord,
    StorageCode,
    StorageError,
    StoredAssessment,
)
from classroom.storage.fencing import RESERVED_CONTEXT, active_lease
from classroom.storage.memory import add_observations
from classroom.storage.models import (
    Answer,
    Assessment,
    Learner,
    Lesson,
    Question,
    Quiz,
    Submission,
    Topic,
)
from classroom.storage.repository import Repository, as_utc, now, owned_lesson, require_current
from classroom.workflow.contracts import (
    SCHEMA_VERSION,
    CompletedAssessment,
    LearnerLesson,
    LessonStatus,
    dump,
)


def _lesson_record(row: Lesson) -> LessonRecord:
    return LessonRecord.model_validate(row, from_attributes=True)


async def _quiz(session: AsyncSession, lesson: Lesson) -> InternalQuiz:
    questions = (
        await session.scalars(
            select(Question)
            .where(Question.lesson_id == lesson.id, Question.owner_id == lesson.owner_id)
            .order_by(Question.position)
        )
    ).all()
    if not questions:
        raise StorageError(StorageCode.NOT_READY)
    return InternalQuiz(
        topic_id=lesson.topic_id,
        questions=tuple(
            QuizQuestion(
                learner=LearnerQuestion(
                    id=row.id, stem=row.stem, concept_id=row.concept_id, options=row.options
                ),
                answer_key={"correct_option_id": row.correct_option_id},
            )
            for row in questions
        ),
    )


async def _submission(session: AsyncSession, lesson: Lesson) -> Submission | None:
    return await session.scalar(
        select(Submission).where(
            Submission.lesson_id == lesson.id, Submission.owner_id == lesson.owner_id
        )
    )


async def _answer_rows(session: AsyncSession, submission: Submission) -> tuple[Answer, ...]:
    return tuple(
        (
            await session.scalars(
                select(Answer).where(
                    Answer.submission_id == submission.id, Answer.owner_id == submission.owner_id
                )
            )
        ).all()
    )


def _answers(rows: tuple[Answer, ...]) -> tuple[StudentAnswer, ...]:
    return tuple(
        StudentAnswer(question_id=row.question_id, selected_option_id=row.selected_option_id)
        for row in rows
    )


async def _stored_assessment(
    session: AsyncSession, lesson: Lesson, submitted: Submission, record: Assessment
) -> StoredAssessment:
    quiz = await _quiz(session, lesson)
    rows = await _answer_rows(session, submitted)
    score = grade_quiz(quiz, _answers(rows))
    evidence = {item.question_id: item for item in score.results}
    if (
        score.correct_count != record.correct_count
        or score.total_count != record.total_count
        or any(row.is_correct != evidence[row.question_id].is_correct for row in rows)
    ):
        raise StorageError(StorageCode.INCONSISTENT)
    return StoredAssessment(
        lesson_id=lesson.id,
        submission_id=submitted.id,
        score=score,
        feedback_status=record.feedback_status,
        feedback_failure=record.feedback_failure,
        observations=tuple(
            MisconceptionObservation(
                evidence=evidence[UUID(item["question_id"])],
                possible_misconception=item["possible_misconception"],
                correction=item["correction"],
            )
            for item in record.feedback
        ),
        completed_at=as_utc(record.completed_at) if record.completed_at is not None else None,
        retest=await retest_outcome(session, lesson, submitted, record),
    )


async def accept_submission(
    session: AsyncSession, learner: Learner, lesson_id: UUID, answers: tuple[StudentAnswer, ...]
) -> AcceptedSubmission:
    owner = learner.id
    lesson = await owned_lesson(session, owner, lesson_id)
    if lesson.status != "completed":
        require_current(lesson, learner)
    quiz = await _quiz(session, lesson)
    try:
        accepted = validate_submission(quiz, answers)
    except SubmissionError:
        raise StorageError(StorageCode.INVALID_INPUT) from None
    submitted = await _submission(session, lesson)
    if submitted is not None:
        previous = validate_submission(quiz, _answers(await _answer_rows(session, submitted)))
        if accepted != previous:
            raise StorageError(StorageCode.CONFLICT)
        return AcceptedSubmission(id=submitted.id, lesson_id=lesson.id, answers=accepted)
    score = grade_quiz(quiz, accepted)
    timestamp = now()
    submitted = Submission(id=uuid4(), lesson_id=lesson.id, owner_id=owner, accepted_at=timestamp)
    session.add(submitted)
    await session.flush()
    session.add_all(
        Answer(
            lesson_id=lesson.id,
            owner_id=owner,
            submission_id=submitted.id,
            question_id=result.question_id,
            selected_option_id=result.selected_option.id.value,
            is_correct=result.is_correct,
        )
        for result in score.results
    )
    session.add(
        Assessment(
            lesson_id=lesson.id,
            owner_id=owner,
            submission_id=submitted.id,
            correct_count=score.correct_count,
            total_count=score.total_count,
            feedback_status="pending",
            feedback=[],
            graded_at=timestamp,
        )
    )
    lesson.status = "submitted"
    lesson.updated_at = timestamp
    return AcceptedSubmission(id=submitted.id, lesson_id=lesson.id, answers=accepted)


class AssessmentRepository(Repository):
    async def create_lesson(
        self,
        owner: UUID,
        lesson_id: UUID,
        context: StudentLearningContext,
        *,
        expected_epoch: int | None = None,
    ) -> LessonRecord:
        encoded = json.dumps(dump(context), sort_keys=True, separators=(",", ":"))
        fingerprint = hashlib.sha256(encoded.encode()).hexdigest()
        async with self._owned_write(owner) as (session, learner):
            recall = context.adaptive_recall
            if (context.previous_misconceptions and expected_epoch is None) or (
                expected_epoch is not None and expected_epoch != learner.memory_epoch
            ):
                raise StorageError(StorageCode.STALE_EPOCH)
            row = await session.scalar(
                select(Lesson).where(Lesson.id == lesson_id, Lesson.owner_id == owner)
            )
            if row is not None:
                if row.status != "completed":
                    require_current(row, learner)
                lease = active_lease.get()
                reserved = (
                    row.status == "created"
                    and row.context_digest == RESERVED_CONTEXT
                    and lease is not None
                    and lease.lesson_id == row.id
                    and lease.kind == "prepare"
                )
                if row.context_digest != fingerprint and not reserved:
                    raise StorageError(StorageCode.CONFLICT)
                if row.status == "created":
                    await validate_recalled_evidence(session, owner, context)
                return _lesson_record(row)
            if await reviewed_topic(session, context.topic.id) != context.topic:
                raise StorageError(StorageCode.INVALID_INPUT)
            if recall is not None:
                topic = await session.get(Topic, context.topic.id)
                if topic is None or topic.catalog_version != recall.catalog_version:
                    raise StorageError(StorageCode.CONFLICT)
                await validate_recalled_evidence(session, owner, context)
            timestamp = now()
            row = Lesson(
                id=lesson_id,
                owner_id=owner,
                topic_id=context.topic.id,
                memory_epoch=learner.memory_epoch,
                context_digest=fingerprint,
                status="created",
                graph_version=SCHEMA_VERSION,
                checkpoint_cleanup_pending=False,
                created_at=timestamp,
                updated_at=timestamp,
            )
            session.add(row)
            await session.flush()
            return _lesson_record(row)

    async def get_lesson(self, owner: UUID, lesson_id: UUID) -> LessonRecord:
        async with self._read() as session:
            return _lesson_record(await owned_lesson(session, owner, lesson_id))

    async def history(self, owner: UUID, *, limit: int = 20) -> tuple[LessonHistoryEntry, ...]:
        if type(limit) is not int or not 1 <= limit <= 50:
            raise StorageError(StorageCode.INVALID_INPUT)
        async with self._read() as session:
            if await session.get(Learner, owner) is None:
                raise StorageError(StorageCode.NOT_FOUND)
            rows = await session.scalars(
                select(Lesson)
                .where(Lesson.owner_id == owner)
                .order_by(Lesson.created_at.desc(), Lesson.id.desc())
                .limit(limit)
            )
            return tuple(
                LessonHistoryEntry(
                    lesson_id=row.id,
                    topic_id=row.topic_id,
                    status=row.status,
                    created_at=as_utc(row.created_at),
                )
                for row in rows
            )

    async def verify_checkpoint_quiz(
        self, owner: UUID, lesson_id: UUID, quiz: InternalQuiz
    ) -> None:
        async with self._read() as session:
            lesson = await owned_lesson(session, owner, lesson_id)
            if lesson.status == "invalidated":
                raise StorageError(StorageCode.STALE_EPOCH)
            if await _quiz(session, lesson) != quiz:
                raise StorageError(StorageCode.RECOVERY_REQUIRED)

    async def require_active(self, owner: UUID, lesson_id: UUID) -> LessonRecord:
        async with self._owned_write(owner) as (session, learner):
            lesson = await owned_lesson(session, owner, lesson_id)
            require_current(lesson, learner)
            return _lesson_record(lesson)

    async def publish(
        self,
        owner: UUID,
        lesson_id: UUID,
        quiz: InternalQuiz,
        view: LearnerLesson,
        *,
        primary_retest_id: UUID | None = None,
    ) -> None:
        if (
            view.lesson_id != lesson_id
            or view.status != LessonStatus.AWAITING_ANSWERS
            or view.quiz != quiz.for_learner()
            or view.explanation is None
            or view.explanation.topic_id != quiz.topic_id
            or bool(view.adaptation and view.adaptation.includes_targeted_retest)
            != (primary_retest_id is not None)
        ):
            raise StorageError(StorageCode.INVALID_INPUT)
        async with self._owned_write(owner) as (session, learner):
            lesson = await owned_lesson(session, owner, lesson_id)
            require_current(lesson, learner)
            if lesson.topic_id != quiz.topic_id:
                raise StorageError(StorageCode.INVALID_INPUT)
            existing = await session.get(Quiz, lesson_id)
            if existing is not None:
                if (
                    LearnerLesson.model_validate(existing.learner_content) != view
                    or await _quiz(session, lesson) != quiz
                ):
                    raise StorageError(StorageCode.CONFLICT)
                if primary_retest_id is not None:
                    target = await adaptive_target(session, lesson)
                    if target is None or target.observation_id != primary_retest_id:
                        raise StorageError(StorageCode.CONFLICT)
                return
            timestamp = now()
            session.add(
                Quiz(
                    lesson_id=lesson.id,
                    owner_id=owner,
                    topic_id=lesson.topic_id,
                    learner_content=dump(view),
                    published_at=timestamp,
                    gate_id=uuid4(),
                    gate_expires_at=timestamp + GATE_LIFETIME,
                )
            )
            await session.flush()
            questions = tuple(
                Question(
                    lesson_id=lesson.id,
                    id=item.learner.id,
                    owner_id=owner,
                    topic_id=lesson.topic_id,
                    concept_id=item.learner.concept_id,
                    stem=item.learner.stem,
                    position=position,
                    options=[dump(option) for option in item.learner.options],
                    correct_option_id=item.answer_key.correct_option_id.value,
                )
                for position, item in enumerate(quiz.questions)
            )
            session.add_all(questions)
            if primary_retest_id is not None:
                await session.flush()
                await bind_adaptive_target(session, lesson, questions[0], primary_retest_id)
            lesson.status = "published"
            lesson.updated_at = timestamp

    async def get_published_view(self, owner: UUID, lesson_id: UUID) -> LearnerLesson:
        async with self._read() as session:
            record = (
                await session.execute(
                    select(Lesson, Quiz)
                    .outerjoin(
                        Quiz, (Quiz.lesson_id == Lesson.id) & (Quiz.owner_id == Lesson.owner_id)
                    )
                    .where(Lesson.id == lesson_id, Lesson.owner_id == owner)
                )
            ).one_or_none()
            if record is None:
                raise StorageError(StorageCode.NOT_FOUND)
            lesson, quiz = record
            if lesson.status == "invalidated":
                raise StorageError(StorageCode.STALE_EPOCH)
            if quiz is None:
                raise StorageError(StorageCode.NOT_READY)
            status = {
                "published": LessonStatus.AWAITING_ANSWERS,
                "submitted": LessonStatus.PROCESSING_SUBMISSION,
                "completed": LessonStatus.COMPLETED,
            }[lesson.status]
            return LearnerLesson.model_validate(
                {**quiz.learner_content, "lesson_id": lesson.id, "status": status}
            )

    async def accept_submission(
        self, owner: UUID, lesson_id: UUID, answers: tuple[StudentAnswer, ...]
    ) -> AcceptedSubmission:
        async with self._owned_write(owner) as (session, learner):
            return await accept_submission(session, learner, lesson_id, answers)

    async def get_accepted(self, owner: UUID, lesson_id: UUID) -> AcceptedSubmission:
        async with self._read() as session:
            lesson = await owned_lesson(session, owner, lesson_id)
            submitted = await _submission(session, lesson)
            if submitted is None:
                raise StorageError(StorageCode.NOT_READY)
            quiz = await _quiz(session, lesson)
            answers = validate_submission(quiz, _answers(await _answer_rows(session, submitted)))
            return AcceptedSubmission(id=submitted.id, lesson_id=lesson.id, answers=answers)

    async def get_assessment(self, owner: UUID, lesson_id: UUID) -> StoredAssessment:
        async with self._read() as session:
            lesson = await owned_lesson(session, owner, lesson_id)
            submitted = await _submission(session, lesson)
            record = await session.get(Assessment, submitted.id) if submitted else None
            if record is None:
                raise StorageError(StorageCode.NOT_READY)
            return await _stored_assessment(session, lesson, submitted, record)

    async def finalize(
        self,
        owner: UUID,
        completed: CompletedAssessment,
        *,
        metadata: AgentExecutionMetadata | None = None,
    ) -> StoredAssessment:
        async with self._owned_write(owner) as (session, learner):
            lesson = await owned_lesson(session, owner, completed.lesson_id)
            require_current(lesson, learner)
            submitted = await _submission(session, lesson)
            record = await session.get(Assessment, submitted.id) if submitted else None
            if record is None:
                raise StorageError(StorageCode.NOT_READY)
            stored = await _stored_assessment(session, lesson, submitted, record)
            if completed.score != stored.score:
                raise StorageError(StorageCode.CONFLICT)
            wrong = {row.question_id: row for row in stored.score.results if not row.is_correct}
            notes = {row.evidence.question_id: row for row in completed.observations}
            failure = completed.feedback_failure
            if len(notes) != len(completed.observations) or (
                failure is not None and (not wrong or notes)
            ):
                raise StorageError(StorageCode.INVALID_INPUT)
            if failure is None and (
                notes.keys() != wrong.keys()
                or any(note.evidence != wrong[key] for key, note in notes.items())
            ):
                raise StorageError(StorageCode.INVALID_INPUT)
            observations = tuple(notes[key] for key in wrong if key in notes)
            if record.completed_at is not None:
                if observations != stored.observations or failure != stored.feedback_failure:
                    raise StorageError(StorageCode.CONFLICT)
                return stored
            timestamp = now()
            record.feedback_status = (
                "unavailable" if failure else "available" if observations else "not_needed"
            )
            record.feedback_failure = dump(failure) if failure else None
            record.feedback = [
                {
                    "question_id": str(item.evidence.question_id),
                    "possible_misconception": item.possible_misconception,
                    "correction": item.correction,
                }
                for item in observations
            ]
            record.completed_at = timestamp
            lesson.status = "completed"
            lesson.updated_at = timestamp
            await resolve_adaptive_retest(session, lesson, submitted, timestamp)
            await add_observations(session, lesson, submitted, observations, metadata, timestamp)
            return StoredAssessment(
                lesson_id=lesson.id,
                submission_id=submitted.id,
                score=stored.score,
                feedback_status=record.feedback_status,
                observations=observations,
                feedback_failure=failure,
                completed_at=timestamp,
                retest=await retest_outcome(session, lesson, submitted, record),
            )
