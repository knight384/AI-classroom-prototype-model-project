from datetime import datetime
from typing import Literal
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    LargeBinary,
    String,
    UniqueConstraint,
    func,
    select,
)
from sqlalchemy.orm import Mapped, deferred, mapped_column

from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.models import Base
from classroom.storage.notes import withdraw_notes
from classroom.storage.repository import Repository, as_utc, now
from classroom.storage.tutor import withdraw_document
from classroom.study_contracts import StudyDocumentView, StudyPage

MAX_DOCUMENTS = 20


class StudyDocument(Base):
    __tablename__ = "study_documents"
    __table_args__ = (
        UniqueConstraint("owner_id", "digest", name="uq_study_owner_digest"),
        Index("ix_study_owner_created", "owner_id", "created_at", "id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("learners.id"))
    name: Mapped[str] = mapped_column(String(120))
    media_type: Mapped[str] = mapped_column(String(24))
    digest: Mapped[str] = mapped_column(String(64))
    size_bytes: Mapped[int]
    status: Mapped[Literal["queued", "processing", "ready", "failed"]] = mapped_column(
        String(12),
        CheckConstraint(
            "status IN ('queued','processing','ready','failed')",
            name="ck_study_document_status",
        ),
        server_default="ready",
    )
    page_count: Mapped[int]
    original: Mapped[bytes] = deferred(mapped_column(LargeBinary))
    pages: Mapped[list[str]] = deferred(mapped_column(JSON))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


def view(row: StudyDocument) -> StudyDocumentView:
    return StudyDocumentView(
        id=row.id,
        name=row.name,
        media_type=row.media_type,
        size_bytes=row.size_bytes,
        page_count=row.page_count,
        status=row.status,
        created_at=as_utc(row.created_at),
    )


class StudyRepository(Repository):
    async def find(self, owner: UUID, digest: str) -> StudyDocumentView | None:
        async with self._read() as session:
            row = await session.scalar(
                select(StudyDocument).where(
                    StudyDocument.owner_id == owner, StudyDocument.digest == digest
                )
            )
            return view(row) if row is not None else None

    async def save(
        self, owner: UUID, name: str, media_type: str, digest: str, data: bytes, pages: list[str]
    ) -> StudyDocumentView | None:
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            owned = select(StudyDocument).where(StudyDocument.owner_id == owner)
            prior = await session.scalar(owned.where(StudyDocument.digest == digest))
            if prior is not None:
                return view(prior)
            count = await session.scalar(
                select(func.count())
                .select_from(StudyDocument)
                .where(StudyDocument.owner_id == owner)
            )
            if count is not None and count >= MAX_DOCUMENTS:
                return None
            document = StudyDocument(
                id=uuid4(),
                owner_id=owner,
                name=name,
                media_type=media_type,
                digest=digest,
                size_bytes=len(data),
                page_count=len(pages),
                status="ready",
                original=data,
                pages=pages,
                created_at=now(),
            )
            session.add(document)
            return view(document)

    async def list_documents(self, owner: UUID) -> tuple[StudyDocumentView, ...]:
        async with self._read() as session:
            rows = await session.scalars(
                select(StudyDocument)
                .where(StudyDocument.owner_id == owner)
                .order_by(StudyDocument.created_at.desc(), StudyDocument.id.desc())
                .limit(MAX_DOCUMENTS)
            )
            return tuple(view(row) for row in rows)

    async def page(self, owner: UUID, document: UUID, number: int) -> StudyPage:
        async with self._read() as session:
            pages = await session.scalar(
                select(StudyDocument.pages).where(
                    StudyDocument.owner_id == owner,
                    StudyDocument.id == document,
                    StudyDocument.status == "ready",
                )
            )
            if pages is None or not 0 < number <= len(pages):
                raise StorageError(StorageCode.NOT_FOUND)
            return StudyPage(number=number, text=pages[number - 1])

    async def source_pages(
        self, owner: UUID, documents: tuple[UUID, ...]
    ) -> tuple[tuple[UUID, str, list[str]], ...]:
        async with self._read() as session:
            rows = await session.execute(
                select(StudyDocument.id, StudyDocument.name, StudyDocument.pages).where(
                    StudyDocument.owner_id == owner,
                    StudyDocument.id.in_(documents),
                    StudyDocument.status == "ready",
                )
            )
            return tuple((identifier, name, pages) for identifier, name, pages in rows)

    async def delete(self, owner: UUID, document: UUID) -> None:
        async with self._owned_write(owner) as (session, learner):
            row = await session.scalar(
                select(StudyDocument).where(
                    StudyDocument.owner_id == owner, StudyDocument.id == document
                )
            )
            if row is None or learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            await withdraw_document(session, owner, document)
            await withdraw_notes(session, owner, document)
            await session.delete(row)
