from datetime import datetime
from typing import Literal
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    func,
    select,
    update,
)
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy.orm import Mapped, deferred, mapped_column

from classroom.job_contracts import JobError, JobKind, JobState, Lease
from classroom.storage.capacity import study_capacity
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.fencing import active_lease, lease_conditions
from classroom.storage.models import Base, Job
from classroom.storage.notes import withdraw_notes
from classroom.storage.repository import Repository, as_utc, now
from classroom.storage.study_originals import DatabaseOriginals, OriginalStore
from classroom.storage.tutor import withdraw_document
from classroom.study_contracts import StudyDocumentView, StudyPage

MAX_DOCUMENTS = 20


class StudyDocument(Base):
    __tablename__ = "study_documents"
    __table_args__ = (
        UniqueConstraint("owner_id", "digest", name="uq_study_owner_digest"),
        Index("uq_study_document_id_owner", "id", "owner_id", unique=True),
        Index("ix_study_owner_created", "owner_id", "created_at", "id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("learners.id"))
    name: Mapped[str] = mapped_column(String(120))
    media_type: Mapped[str] = mapped_column(String(96))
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
    pages: Mapped[list[str]] = deferred(mapped_column(JSON, nullable=False))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class StudyUploadCommand(Base):
    __tablename__ = "study_upload_commands"

    owner_id: Mapped[UUID] = mapped_column(ForeignKey("learners.id"), primary_key=True)
    command_id: Mapped[UUID] = mapped_column(primary_key=True)
    digest: Mapped[str] = mapped_column(String(64))
    document_id: Mapped[UUID]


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
    def __init__(
        self, sessions: async_sessionmaker[AsyncSession], originals: OriginalStore | None = None
    ) -> None:
        super().__init__(sessions)
        self.originals = originals if originals is not None else DatabaseOriginals()

    async def accept(
        self,
        owner: UUID,
        name: str,
        media_type: str,
        digest: str,
        data: bytes,
        command: UUID,
        max_attempts: int,
        *,
        max_documents: int = MAX_DOCUMENTS,
        max_bytes: int = 40 * 1024 * 1024,
        max_receipts: int = 200,
    ) -> StudyDocumentView:
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            owned = select(StudyDocument).where(StudyDocument.owner_id == owner)
            receipt = await session.get(StudyUploadCommand, (owner, command))
            if receipt is not None:
                if receipt.digest != digest:
                    raise StorageError(StorageCode.CONFLICT)
                previous = await session.scalar(
                    owned.where(StudyDocument.id == receipt.document_id)
                )
                if previous is None:
                    raise StorageError(StorageCode.NOT_FOUND)
                return view(previous)
            # Bound receipts retained as deletion tombstones pending the retention policy.
            command_count = await session.scalar(
                select(func.count())
                .select_from(StudyUploadCommand)
                .where(StudyUploadCommand.owner_id == owner)
            )
            if command_count is not None and command_count >= max_receipts:
                raise StorageError(StorageCode.CONFLICT)
            prior = await session.scalar(owned.where(StudyDocument.digest == digest))
            if prior is not None:
                session.add(
                    StudyUploadCommand(
                        owner_id=owner, command_id=command, digest=digest, document_id=prior.id
                    )
                )
                return view(prior)
            count, stored_bytes = (
                await session.execute(
                    select(func.count(), func.coalesce(func.sum(StudyDocument.size_bytes), 0))
                    .select_from(StudyDocument)
                    .where(StudyDocument.owner_id == owner)
                )
            ).one()
            if count >= max_documents or stored_bytes + len(data) > max_bytes:
                raise StorageError(StorageCode.CONFLICT)
            timestamp = now()
            await study_capacity(session, owner)
            document = StudyDocument(
                id=uuid4(),
                owner_id=owner,
                name=name,
                media_type=media_type,
                digest=digest,
                size_bytes=len(data),
                page_count=0,
                status="queued",
                pages=[],
                created_at=timestamp,
            )
            session.add(document)
            await session.flush()
            self.originals.put(session, owner, document.id, data)
            session.add_all(
                (
                    Job(
                        id=uuid4(),
                        owner_id=owner,
                        operation_id=document.id,
                        memory_epoch=learner.memory_epoch,
                        kind=JobKind.DOCUMENT,
                        state=JobState.QUEUED,
                        attempts=0,
                        max_attempts=max_attempts,
                        generation=0,
                        scheduled_at=timestamp,
                        created_at=timestamp,
                        updated_at=timestamp,
                    ),
                    StudyUploadCommand(
                        owner_id=owner, command_id=command, digest=digest, document_id=document.id
                    ),
                )
            )
            return view(document)

    async def begin_processing(self, lease: Lease) -> tuple[UUID, str, bytes]:
        async with self._owned_write(lease.owner_id) as (session, _):
            if active_lease.get() != lease or lease.kind != JobKind.DOCUMENT:
                raise JobError("lease_lost")
            record = (
                await session.execute(
                    select(StudyDocument.id, StudyDocument.media_type)
                    .join(Job, Job.operation_id == StudyDocument.id)
                    .where(
                        *lease_conditions(lease, now()), StudyDocument.owner_id == lease.owner_id
                    )
                )
            ).one_or_none()
            if record is None:
                raise JobError("lease_lost")
            document_id, media = record
            data = await self.originals.read(session, lease.owner_id, document_id)
            await session.execute(
                update(StudyDocument)
                .where(StudyDocument.id == document_id, StudyDocument.owner_id == lease.owner_id)
                .values(status="processing")
            )
            return document_id, media, data

    async def publish(self, lease: Lease, document_id: UUID, pages: list[str]) -> None:
        async with self._owned_write(lease.owner_id) as (session, _):
            if active_lease.get() != lease or lease.kind != JobKind.DOCUMENT:
                raise JobError("lease_lost")
            result = await session.execute(
                update(Job)
                .where(*lease_conditions(lease, now()), Job.operation_id == document_id)
                .values(
                    state=JobState.SUCCEEDED, lease_owner=None, lease_until=None, updated_at=now()
                )
            )
            if result.rowcount != 1:
                raise JobError("lease_lost")
            updated = await session.execute(
                update(StudyDocument)
                .where(
                    StudyDocument.id == document_id,
                    StudyDocument.owner_id == lease.owner_id,
                    StudyDocument.status == "processing",
                )
                .values(status="ready", pages=pages, page_count=len(pages))
            )
            if updated.rowcount != 1:
                raise JobError("lease_lost")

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

    async def expire(self, cutoff: datetime) -> int:
        async with self._read() as session:
            candidates = (
                await session.execute(
                    select(StudyDocument.owner_id, StudyDocument.id)
                    .where(StudyDocument.created_at <= cutoff)
                    .order_by(StudyDocument.created_at, StudyDocument.id)
                    .limit(20)
                )
            ).all()
        removed = 0
        for owner, identifier in candidates:
            try:
                await self.delete(owner, identifier, expired_before=cutoff)
            except StorageError as exc:
                if exc.code != StorageCode.NOT_FOUND:
                    raise
            else:
                removed += 1
        return removed

    async def delete(
        self, owner: UUID, document: UUID, *, expired_before: datetime | None = None
    ) -> None:
        async with self._owned_write(owner, retention=expired_before is not None) as (
            session,
            learner,
        ):
            row = await session.scalar(
                select(StudyDocument).where(
                    StudyDocument.owner_id == owner, StudyDocument.id == document
                )
            )
            if (
                row is None
                or expired_before is None
                and learner.account_status != "active"
                or expired_before is not None
                and as_utc(row.created_at) > expired_before
            ):
                raise StorageError(StorageCode.NOT_FOUND)
            from classroom.storage.card_generation import invalidate_batches
            from classroom.storage.note_jobs import invalidate_note_commands
            from classroom.storage.tutor_jobs import invalidate_commands

            await invalidate_commands(session, owner, document=document)
            await invalidate_batches(session, owner, document=document)
            await withdraw_document(session, owner, document)
            await invalidate_note_commands(session, owner, document=document)
            from classroom.storage.visuals import withdraw_document_visuals

            await withdraw_document_visuals(session, owner, document)
            await withdraw_notes(session, owner, document)
            await session.execute(
                Job.__table__.delete().where(
                    Job.owner_id == owner,
                    Job.kind == JobKind.DOCUMENT,
                    Job.operation_id == document,
                )
            )
            await self.originals.remove(session, owner, document)
            await session.delete(row)
