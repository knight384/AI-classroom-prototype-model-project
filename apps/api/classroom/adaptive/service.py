from uuid import UUID

from classroom.adaptive.catalog import MVP_CURRICULUM, Curriculum
from classroom.domain.lesson import AdaptiveRecall, StudentLearningContext
from classroom.storage.catalog import CatalogRepository
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.memory import MemoryRepository
from classroom.storage.service import PersistentClassroom
from classroom.workflow.contracts import LearnerLesson

RECALL_POLICY_VERSION = "ranked-recall-1"


class AdaptiveClassroom:
    """Build bounded context from reviewed evidence for trusted owned lesson starts."""

    def __init__(
        self,
        catalog: CatalogRepository,
        memory: MemoryRepository,
        classroom: PersistentClassroom,
        *,
        curriculum: Curriculum = MVP_CURRICULUM,
    ) -> None:
        self._catalog = catalog
        self._memory = memory
        self._classroom = classroom
        self._curriculum = curriculum

    async def install_catalog(self) -> None:
        """Run the curated catalog registration as an explicit bootstrap step."""
        for entry in self._curriculum.topics:
            topic, _, _ = self._curriculum.topic(entry.id)
            await self._catalog.register_topic(topic, catalog_version=self._curriculum.version)

    async def build_context(self, owner: UUID, topic_id: str) -> StudentLearningContext:
        try:
            expected, direct, related = self._curriculum.topic(topic_id)
        except StopIteration:
            raise StorageError(StorageCode.NOT_FOUND) from None
        topic = await self._catalog.get_topic(topic_id)
        if topic != expected:
            raise StorageError(StorageCode.CONFLICT)
        epoch, candidates = await self._memory.recall(owner, direct=direct, related=related)
        return StudentLearningContext(
            topic=topic,
            previous_misconceptions=tuple(item.misconception for item in candidates),
            adaptive_recall=AdaptiveRecall(
                memory_epoch=epoch,
                catalog_version=self._curriculum.version,
                policy_version=RECALL_POLICY_VERSION,
                observation_ids=tuple(item.observation_id for item in candidates),
                primary_target=candidates[0] if candidates else None,
            ),
        )

    async def start_lesson(
        self, owner: UUID, topic_id: str, *, lesson_id: UUID | None = None
    ) -> LearnerLesson:
        if lesson_id is not None:
            existing = await self._classroom.recover_preparation(owner, lesson_id, topic_id)
            if existing is not None:
                return existing
        context = await self.build_context(owner, topic_id)
        assert context.adaptive_recall is not None
        return await self._classroom.start_lesson(
            owner, context, lesson_id=lesson_id, expected_epoch=context.adaptive_recall.memory_epoch
        )
