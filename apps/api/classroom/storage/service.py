import asyncio
from uuid import UUID, uuid4

from classroom.domain.assessment import StudentAnswer
from classroom.domain.lesson import StudentLearningContext
from classroom.storage.assessment import AssessmentRepository
from classroom.storage.contracts import (
    AcceptedSubmission,
    MemoryClearResult,
    StorageCode,
    StorageError,
    StoredAssessment,
)
from classroom.storage.memory import MemoryRepository
from classroom.workflow.contracts import (
    LearnerLesson,
    LessonStatus,
    WorkflowError,
    WorkflowErrorCode,
)
from classroom.workflow.engine import ClassroomEngine


class StudentMemoryService:
    """Invalidate recall first, then attempt separate checkpoint cleanup."""

    def __init__(self, memory: MemoryRepository, engine: ClassroomEngine) -> None:
        self._memory = memory
        self._engine = engine
        self._locks = tuple(asyncio.Lock() for _ in range(64))

    def owner_lock(self, owner: UUID) -> asyncio.Lock:
        return self._locks[owner.int % len(self._locks)]

    async def clear_memory(self, owner: UUID) -> MemoryClearResult:
        async with self.owner_lock(owner):
            epoch = await self._memory.advance_epoch(owner)
            remaining = await self._retry_pending(owner)
            return MemoryClearResult(memory_epoch=epoch, checkpoint_cleanup_pending=remaining)

    async def retry_checkpoint_cleanup(self, owner: UUID) -> bool:
        async with self.owner_lock(owner):
            return await self._retry_pending(owner)

    async def _retry_pending(self, owner: UUID) -> bool:
        for lesson_id in await self._memory.pending_checkpoint_cleanup(owner):
            await self._purge(owner, lesson_id)
        return bool(await self._memory.pending_checkpoint_cleanup(owner))

    async def retire_stale_checkpoint(self, owner: UUID, lesson_id: UUID) -> None:
        await self._memory.requeue_checkpoint_cleanup(owner, lesson_id)
        await self._purge(owner, lesson_id)

    async def _purge(self, owner: UUID, lesson_id: UUID) -> None:
        try:
            await self._engine.delete_checkpoint(lesson_id)
        except WorkflowError:
            return  # Keep the persisted pending marker for retry.
        await self._memory.checkpoint_purged(owner, lesson_id)


class PersistentClassroom:
    """Trusted owner-scoped composition. No business transaction spans a model call."""

    def __init__(
        self,
        assessments: AssessmentRepository,
        memory: StudentMemoryService,
        engine: ClassroomEngine,
    ) -> None:
        self._assessments = assessments
        self._memory = memory
        self._engine = engine

    async def start_lesson(
        self,
        owner: UUID,
        context: StudentLearningContext,
        *,
        lesson_id: UUID | None = None,
        expected_epoch: int | None = None,
    ) -> LearnerLesson:
        async with self._memory.owner_lock(owner):
            return await self._start(owner, context, lesson_id or uuid4(), expected_epoch)

    async def recover_preparation(
        self, owner: UUID, lesson_id: UUID, topic_id: str
    ) -> LearnerLesson | None:
        async with self._memory.owner_lock(owner):
            try:
                lesson = await self._assessments.get_lesson(owner, lesson_id)
            except StorageError as exc:
                if exc.code != StorageCode.NOT_FOUND:
                    raise
                return None
            if lesson.topic_id != topic_id:
                raise StorageError(StorageCode.CONFLICT)
            if lesson.status != "created":
                return await self._assessments.get_published_view(owner, lesson_id)
            await self._assessments.require_active(owner, lesson_id)
            try:
                context = await self._engine.get_learning_context(lesson_id)
            except WorkflowError as exc:
                if exc.code != WorkflowErrorCode.NOT_FOUND:
                    raise
                return None
            return await self._start(owner, context, lesson_id, lesson.memory_epoch)

    async def _start(
        self,
        owner: UUID,
        context: StudentLearningContext,
        lesson_id: UUID,
        expected_epoch: int | None,
    ) -> LearnerLesson:
        filtered = context.relevant_only()
        lesson = await self._assessments.create_lesson(
            owner, lesson_id, filtered, expected_epoch=expected_epoch
        )
        if lesson.status != "created":
            return await self._assessments.get_published_view(owner, lesson.id)
        try:
            view = await self._engine.start_lesson(filtered, lesson_id=lesson.id)
            if view.status == LessonStatus.AWAITING_ANSWERS:
                quiz = await self._engine.get_private_quiz(lesson.id)
                recall = filtered.adaptive_recall
                target = recall.primary_target if recall else None
                if target is None:
                    await self._assessments.publish(owner, lesson.id, quiz, view)
                else:
                    await self._assessments.publish(
                        owner, lesson.id, quiz, view, primary_retest_id=target.observation_id
                    )
            else:
                await self._assessments.require_active(owner, lesson.id)
        except StorageError as exc:
            if exc.code == StorageCode.STALE_EPOCH:
                await self._memory.retire_stale_checkpoint(owner, lesson.id)
            raise
        return view

    async def get_lesson(self, owner: UUID, lesson_id: UUID) -> LearnerLesson:
        lesson = await self._assessments.get_lesson(owner, lesson_id)
        if lesson.status != "created":
            return await self._assessments.get_published_view(owner, lesson_id)
        try:
            view = await self._engine.get_lesson(lesson_id)
        except WorkflowError as exc:
            if exc.code != WorkflowErrorCode.NOT_FOUND:
                raise
            view = LearnerLesson(lesson_id=lesson_id, status=LessonStatus.CREATED)
        await self._assessments.require_active(owner, lesson_id)
        # A checkpoint can be ahead of business publication after interruption.
        status = view.status
        if status == LessonStatus.AWAITING_ANSWERS:
            status = LessonStatus.GENERATING_ASSESSMENT
        return LearnerLesson(lesson_id=lesson_id, status=status, failure=view.failure)

    async def submit_answers(
        self, owner: UUID, lesson_id: UUID, answers: tuple[StudentAnswer, ...]
    ) -> StoredAssessment:
        async with self._memory.owner_lock(owner):
            accepted = await self._assessments.accept_submission(owner, lesson_id, answers)
            return await self._finish(owner, accepted)

    async def resume_accepted(self, owner: UUID, lesson_id: UUID) -> StoredAssessment:
        async with self._memory.owner_lock(owner):
            return await self._finish(owner, await self._assessments.get_accepted(owner, lesson_id))

    async def get_assessment(self, owner: UUID, lesson_id: UUID) -> StoredAssessment:
        return await self._assessments.get_assessment(owner, lesson_id)

    async def verify_published_checkpoint(self, owner: UUID, lesson_id: UUID) -> None:
        await self._assessments.require_active(owner, lesson_id)
        try:
            quiz = await self._engine.get_private_quiz(lesson_id)
        except WorkflowError as exc:
            if exc.code not in {
                WorkflowErrorCode.NOT_FOUND,
                WorkflowErrorCode.NOT_READY,
                WorkflowErrorCode.INVALID_CHECKPOINT,
            }:
                raise
            raise StorageError(StorageCode.RECOVERY_REQUIRED) from None
        await self._assessments.verify_checkpoint_quiz(owner, lesson_id, quiz)

    async def _finish(self, owner: UUID, accepted: AcceptedSubmission) -> StoredAssessment:
        lesson_id = accepted.lesson_id
        stored = await self.get_assessment(owner, lesson_id)
        if stored.completed_at is not None:
            return stored
        try:
            await self.verify_published_checkpoint(owner, lesson_id)
            await self._engine.submit_answers(lesson_id, accepted.answers)
            completed = await self._engine.get_assessment(lesson_id)
            metadata = await self._engine.get_feedback_metadata(lesson_id)
            return await self._assessments.finalize(owner, completed, metadata=metadata)
        except StorageError as exc:
            if exc.code == StorageCode.STALE_EPOCH:
                await self._memory.retire_stale_checkpoint(owner, lesson_id)
            raise
