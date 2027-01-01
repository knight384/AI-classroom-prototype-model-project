from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import (
    JSON,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    UniqueConstraint,
    func,
    select,
)
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from classroom.note_contracts import NoteEdit, NoteSummary, NoteView
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.models import Base
from classroom.storage.repository import Repository, as_utc, now


class StudyNote(Base):
    __tablename__ = "study_notes"
    __table_args__ = (
        UniqueConstraint("owner_id", "command", name="uq_study_note_command"),
        Index("ix_study_notes_owner", "owner_id", "updated_at", "id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("learners.id"))
    command: Mapped[str] = mapped_column(String(128))
    source: Mapped[dict[str, Any]] = mapped_column(JSON)
    title: Mapped[str | None] = mapped_column(String(120))
    learner_text: Mapped[str] = mapped_column(Text)
    generated: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    sources: Mapped[list[dict[str, Any]]] = mapped_column(JSON)
    revision: Mapped[int]
    deleted: Mapped[bool]
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


def view(row: StudyNote, live: bool) -> NoteView:
    generated = row.generated if live else None
    return NoteView(
        id=row.id,
        title=row.title or (generated["title"] if generated else "Study note"),
        revision=row.revision,
        learner_text=row.learner_text,
        generated=generated,
        sources=row.sources if generated else (),
        withdrawn=generated is None,
    )


async def withdraw_notes(session: AsyncSession, owner: UUID, document: UUID) -> None:
    rows = await session.scalars(
        select(StudyNote).where(StudyNote.owner_id == owner, StudyNote.deleted.is_(False))
    )
    for row in rows:
        if row.generated is not None and str(document) in row.source.get("documents", []):
            row.generated = None
            from classroom.storage.card_generation import invalidate_batches

            await invalidate_batches(session, owner, note=row.id)
            row.sources = []
            row.revision += 1
            row.updated_at = now()


class NoteRepository(Repository):
    async def owned(self, session: AsyncSession, owner: UUID, identifier: UUID) -> StudyNote:
        row = await session.scalar(
            select(StudyNote).where(
                StudyNote.owner_id == owner,
                StudyNote.id == identifier,
                StudyNote.deleted.is_(False),
            )
        )
        if row is None:
            raise StorageError(StorageCode.NOT_FOUND)
        return row

    async def quota(self, session: AsyncSession, owner: UUID) -> None:
        counts = await session.execute(
            select(StudyNote.deleted, func.count())
            .where(StudyNote.owner_id == owner)
            .group_by(StudyNote.deleted)
        )
        grouped = dict(counts.all())
        if grouped.get(False, 0) >= 20 or sum(grouped.values()) >= 200:
            raise StorageError(StorageCode.CONFLICT)

    async def live(self, session: AsyncSession, row: StudyNote) -> bool:
        # Imported here because document deletion also imports the withdrawal helper.
        from classroom.storage.study import StudyDocument

        ids = {UUID(identifier) for identifier in row.source.get("documents", [])}
        if not ids:
            return True
        present = await session.scalars(
            select(StudyDocument.id).where(
                StudyDocument.owner_id == row.owner_id,
                StudyDocument.id.in_(ids),
                StudyDocument.status == "ready",
            )
        )
        return set(present) == ids

    async def read(self, owner: UUID, identifier: UUID) -> NoteView:
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            row = await self.owned(session, owner, identifier)
            return view(row, await self.live(session, row))

    async def list_notes(self, owner: UUID) -> tuple[NoteSummary, ...]:
        async with self._read() as session:
            rows = await session.scalars(
                select(StudyNote)
                .where(StudyNote.owner_id == owner, StudyNote.deleted.is_(False))
                .order_by(StudyNote.updated_at.desc(), StudyNote.id.desc())
                .limit(20)
            )
            items = []
            for row in rows:
                note = view(row, await self.live(session, row))
                items.append(NoteSummary(id=note.id, title=note.title, withdrawn=note.withdrawn))
            return tuple(items)

    async def edit(self, owner: UUID, identifier: UUID, edit: NoteEdit) -> NoteView:
        async with self._owned_write(owner) as (session, learner):
            row = await self.owned(session, owner, identifier)
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            if row.revision != edit.revision:
                raise StorageError(StorageCode.CONFLICT)
            from classroom.storage.card_generation import invalidate_batches

            await invalidate_batches(session, owner, note=row.id)
            row.title = edit.title
            row.learner_text = edit.learner_text
            row.revision += 1
            row.updated_at = now()
            return view(row, await self.live(session, row))

    async def delete(
        self, owner: UUID, identifier: UUID, *, expired_before: datetime | None = None
    ) -> None:
        async with self._owned_write(owner, retention=expired_before is not None) as (
            session,
            learner,
        ):
            row = await self.owned(session, owner, identifier)
            if (
                expired_before is None
                and learner.account_status != "active"
                or expired_before is not None
                and as_utc(row.updated_at) > expired_before
            ):
                raise StorageError(StorageCode.NOT_FOUND)
            from classroom.storage.note_jobs import invalidate_note_commands

            await invalidate_note_commands(session, owner, identifier=identifier)
            row.deleted = True
            row.title = None
            row.learner_text = ""
            row.generated = None
            from classroom.storage.card_generation import invalidate_batches

            await invalidate_batches(session, owner, note=row.id)
            row.sources = []
            row.source = {"fingerprint": row.source["fingerprint"]}
            row.updated_at = now()
