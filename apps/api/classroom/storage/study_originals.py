"""Transactional private original storage shared by SQLite and PostgreSQL."""

from typing import Protocol
from uuid import UUID

from sqlalchemy import ForeignKeyConstraint, LargeBinary, delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.models import Base


class OriginalStore(Protocol):
    def put(self, session: AsyncSession, owner: UUID, document: UUID, body: bytes) -> None: ...

    async def read(self, session: AsyncSession, owner: UUID, document: UUID) -> bytes: ...

    async def remove(self, session: AsyncSession, owner: UUID, document: UUID) -> None: ...


class StudyOriginal(Base):
    __tablename__ = "study_originals"
    __table_args__ = (
        ForeignKeyConstraint(
            ["document_id", "owner_id"],
            ["study_documents.id", "study_documents.owner_id"],
            ondelete="CASCADE",
            name="fk_study_original_document_owner",
        ),
    )

    document_id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID]
    body: Mapped[bytes] = mapped_column(LargeBinary)


class DatabaseOriginals:
    def put(self, session: AsyncSession, owner: UUID, document: UUID, body: bytes) -> None:
        session.add(StudyOriginal(document_id=document, owner_id=owner, body=body))

    async def read(self, session: AsyncSession, owner: UUID, document: UUID) -> bytes:
        value = await session.scalar(
            select(StudyOriginal.body).where(
                StudyOriginal.owner_id == owner,
                StudyOriginal.document_id == document,
            )
        )
        if value is None:
            raise StorageError(StorageCode.NOT_FOUND)
        return value

    async def remove(self, session: AsyncSession, owner: UUID, document: UUID) -> None:
        await session.execute(
            delete(StudyOriginal).where(
                StudyOriginal.owner_id == owner,
                StudyOriginal.document_id == document,
            )
        )
