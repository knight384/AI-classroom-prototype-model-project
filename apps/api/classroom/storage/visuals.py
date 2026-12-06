"""Private saved copies of validated reviewed visuals."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import JSON, DateTime, ForeignKey, Index, String, UniqueConstraint, func, select
from sqlalchemy.orm import Mapped, mapped_column

from classroom.domain.lesson import DomainModel
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.models import Base
from classroom.storage.repository import Repository, as_utc, now
from classroom.visual_contracts import ReviewedVisual
from classroom.visuals import reviewed_visual


class SavedVisualSummary(DomainModel):
    id: UUID
    topic_id: str
    title: str
    created_at: datetime


class SavedVisualView(SavedVisualSummary):
    scene: ReviewedVisual


class SavedVisual(Base):
    __tablename__ = "saved_visuals"
    __table_args__ = (
        UniqueConstraint("owner_id", "command", name="uq_saved_visual_command"),
        Index("ix_saved_visual_owner_created", "owner_id", "created_at", "id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("learners.id"))
    command: Mapped[str] = mapped_column(String(128))
    topic_id: Mapped[str] = mapped_column(String(100))
    scene: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    deleted: Mapped[bool]


def view(row: SavedVisual) -> SavedVisualView:
    if row.deleted or row.scene is None:
        raise StorageError(StorageCode.NOT_FOUND)
    scene = ReviewedVisual.model_validate(row.scene)
    return SavedVisualView(
        id=row.id,
        topic_id=row.topic_id,
        title=scene.title,
        scene=scene,
        created_at=as_utc(row.created_at),
    )


class VisualRepository(Repository):
    async def save(self, owner: UUID, command: str, topic_id: str) -> SavedVisualView:
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            owned = select(SavedVisual).where(SavedVisual.owner_id == owner)
            prior = await session.scalar(owned.where(SavedVisual.command == command))
            if prior is not None:
                if prior.topic_id != topic_id:
                    raise StorageError(StorageCode.CONFLICT)
                return view(prior)
            active, total = (
                await session.execute(
                    select(func.count().filter(SavedVisual.deleted.is_(False)), func.count())
                    .select_from(SavedVisual)
                    .where(SavedVisual.owner_id == owner)
                )
            ).one()
            if active >= 20 or total >= 200:
                raise StorageError(StorageCode.CONFLICT)
            scene = reviewed_visual(topic_id)
            row = SavedVisual(
                id=uuid4(),
                owner_id=owner,
                command=command,
                topic_id=topic_id,
                scene=scene.model_dump(mode="json"),
                created_at=now(),
                deleted=False,
            )
            session.add(row)
            return view(row)

    async def list(self, owner: UUID) -> tuple[SavedVisualSummary, ...]:
        async with self._read() as session:
            rows = await session.scalars(
                select(SavedVisual)
                .where(
                    SavedVisual.owner_id == owner,
                    SavedVisual.deleted.is_(False),
                )
                .order_by(SavedVisual.created_at.desc(), SavedVisual.id)
                .limit(20)
            )
            return tuple(
                SavedVisualSummary(
                    id=row.id,
                    topic_id=row.topic_id,
                    title=view(row).title,
                    created_at=as_utc(row.created_at),
                )
                for row in rows
            )

    async def read(self, owner: UUID, identifier: UUID) -> SavedVisualView:
        async with self._read() as session:
            row = await session.scalar(
                select(SavedVisual).where(
                    SavedVisual.owner_id == owner,
                    SavedVisual.id == identifier,
                )
            )
            if row is None:
                raise StorageError(StorageCode.NOT_FOUND)
            return view(row)

    async def delete(self, owner: UUID, identifier: UUID) -> None:
        async with self._owned_write(owner) as (session, learner):
            row = await session.scalar(
                select(SavedVisual).where(
                    SavedVisual.owner_id == owner,
                    SavedVisual.id == identifier,
                )
            )
            if row is None or row.deleted or learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            row.deleted = True
            row.scene = None
