from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import JSON, DateTime, ForeignKey, Index, String, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, deferred, mapped_column

from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.models import Base
from classroom.storage.repository import Repository, as_utc, now
from classroom.tutor_contracts import ConversationDetail, ConversationSummary, TutorTurn

MAX_CONVERSATIONS = 20
MAX_TURNS = 20


class TutorConversation(Base):
    __tablename__ = "tutor_conversations"
    __table_args__ = (Index("ix_tutor_owner_updated", "owner_id", "updated_at", "id"),)

    id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("learners.id"))
    title: Mapped[str] = mapped_column(String(120))
    turns: Mapped[list[dict[str, Any]]] = deferred(mapped_column(JSON, nullable=False))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


def summary(row: TutorConversation) -> ConversationSummary:
    return ConversationSummary(id=row.id, title=row.title, updated_at=as_utc(row.updated_at))


def detail(row: TutorConversation, turns: list[dict[str, Any]]) -> ConversationDetail:
    return ConversationDetail(
        **summary(row).model_dump(),
        turns=tuple(TutorTurn.model_validate(item["view"]) for item in turns),
    )


class TutorRepository(Repository):
    async def create(self, owner: UUID, title: str) -> ConversationSummary:
        async with self._owned_write(owner) as (session, learner):
            ids = await session.scalars(
                select(TutorConversation.id)
                .where(TutorConversation.owner_id == owner)
                .limit(MAX_CONVERSATIONS)
            )
            if learner.account_status != "active" or len(ids.all()) >= MAX_CONVERSATIONS:
                raise StorageError(StorageCode.CONFLICT)
            row = TutorConversation(
                id=uuid4(), owner_id=owner, title=title, updated_at=now(), turns=[]
            )
            session.add(row)
            return summary(row)

    async def list_conversations(self, owner: UUID) -> tuple[ConversationSummary, ...]:
        async with self._read() as session:
            rows = await session.scalars(
                select(TutorConversation)
                .where(TutorConversation.owner_id == owner)
                .order_by(TutorConversation.updated_at.desc(), TutorConversation.id.desc())
                .limit(MAX_CONVERSATIONS)
            )
            return tuple(summary(row) for row in rows)

    async def snapshot(
        self, owner: UUID, identifier: UUID
    ) -> tuple[ConversationDetail, list[dict[str, Any]]]:
        async with self._read() as session:
            row, turns = await owned_turns(session, owner, identifier)
            return detail(row, turns), turns

    async def change_title(self, owner: UUID, identifier: UUID, title: str) -> ConversationSummary:
        async with self._owned_write(owner) as (session, learner):
            row, _ = await owned_turns(session, owner, identifier)
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            row.title = title
            row.updated_at = now()
            return summary(row)

    async def delete(
        self, owner: UUID, identifier: UUID, *, expired_before: datetime | None = None
    ) -> None:
        async with self._owned_write(owner, retention=expired_before is not None) as (
            session,
            learner,
        ):
            row, _ = await owned_turns(session, owner, identifier)
            if (
                expired_before is None
                and learner.account_status != "active"
                or expired_before is not None
                and as_utc(row.updated_at) > expired_before
            ):
                raise StorageError(StorageCode.NOT_FOUND)
            from classroom.storage.tutor_jobs import invalidate_commands

            await invalidate_commands(session, owner, conversation=identifier)
            await session.delete(row)


async def owned_turns(
    session: AsyncSession, owner: UUID, identifier: UUID
) -> tuple[TutorConversation, list[dict[str, Any]]]:
    result = (
        await session.execute(
            select(TutorConversation, TutorConversation.turns).where(
                TutorConversation.owner_id == owner, TutorConversation.id == identifier
            )
        )
    ).one_or_none()
    if result is None:
        raise StorageError(StorageCode.NOT_FOUND)
    return result[0], result[1]


async def withdraw_document(session: AsyncSession, owner: UUID, document: UUID) -> None:
    rows = await session.execute(
        select(TutorConversation, TutorConversation.turns).where(
            TutorConversation.owner_id == owner
        )
    )
    for row, turns in rows:
        if any(str(document) in turn["documents"] for turn in turns):
            row.turns = [
                {
                    **turn,
                    "view": {
                        "question": turn["view"]["question"],
                        "answer": None,
                        "citations": [],
                        "withdrawn": True,
                    },
                }
                if str(document) in turn["documents"]
                else turn
                for turn in turns
            ]
