from typing import Literal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from classroom.domain.lesson import DomainModel, LearningTopic
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.models import Concept, Learner, Topic, TopicConcept
from classroom.storage.repository import Repository, now


async def reviewed_topic(session: AsyncSession, topic_id: str) -> LearningTopic:
    item = await session.get(Topic, topic_id)
    if item is None:
        raise StorageError(StorageCode.NOT_FOUND)
    concepts = (
        await session.scalars(
            select(Concept)
            .join(TopicConcept, Concept.id == TopicConcept.concept_id)
            .where(TopicConcept.topic_id == topic_id)
            .order_by(TopicConcept.position)
        )
    ).all()
    return LearningTopic(
        id=item.id,
        title=item.title,
        concepts=tuple({"id": concept.id, "label": concept.label} for concept in concepts),
    )


class LearnerAccount(DomainModel):
    learner_id: UUID
    status: Literal["active", "inactive"]


class CatalogRepository(Repository):
    async def provision_learner(self, owner: UUID) -> LearnerAccount:
        await self.create_learner(owner)
        async with self._read() as session:
            row = await session.get(Learner, owner)
            if row is None:
                raise StorageError(StorageCode.NOT_FOUND)
            return LearnerAccount(learner_id=row.id, status=row.account_status)

    async def create_learner(self, owner: UUID) -> None:
        try:
            async with self._transaction() as session:
                if await session.get(Learner, owner) is None:
                    session.add(Learner(id=owner, memory_epoch=0, created_at=now()))
        except StorageError as exc:
            if exc.code != StorageCode.CONFLICT:
                raise
            async with self._read() as session:
                if await session.get(Learner, owner) is None:
                    raise exc

    async def register_topic(self, topic: LearningTopic, *, catalog_version: str) -> None:
        if not catalog_version.strip() or len(catalog_version) > 32:
            raise StorageError(StorageCode.INVALID_INPUT)
        async with self._transaction() as session:
            existing = await session.get(Topic, topic.id)
            if existing is not None:
                if (
                    existing.catalog_version != catalog_version
                    or (await reviewed_topic(session, topic.id)) != topic
                ):
                    raise StorageError(StorageCode.CONFLICT)
                return
            session.add(Topic(id=topic.id, title=topic.title, catalog_version=catalog_version))
            for concept in topic.concepts:
                registered = await session.get(Concept, concept.id)
                if registered is None:
                    session.add(Concept(id=concept.id, label=concept.label))
                elif registered.label != concept.label:
                    raise StorageError(StorageCode.CONFLICT)
            await session.flush()
            session.add_all(
                TopicConcept(topic_id=topic.id, concept_id=concept.id, position=index)
                for index, concept in enumerate(topic.concepts)
            )

    async def get_topic(self, topic_id: str) -> LearningTopic:
        async with self._read() as session:
            return await reviewed_topic(session, topic_id)
