"""Owner-scoped flashcard deck management."""

from datetime import datetime
from hashlib import sha256
from typing import Annotated
from uuid import UUID, uuid4

from pydantic import AfterValidator, StringConstraints
from sqlalchemy import DateTime, ForeignKey, Index, String, UniqueConstraint, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from classroom.domain.lesson import DomainModel, checked_text
from classroom.storage.cards import ManualCard, withdraw_cards
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.models import Base
from classroom.storage.repository import Repository, as_utc, now

DeckTitle = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=120),
    AfterValidator(checked_text),
]


class DeckName(DomainModel):
    title: DeckTitle


class DeckView(DeckName):
    id: UUID
    created_at: datetime


class FlashcardDeck(Base):
    __tablename__ = "flashcard_decks"
    __table_args__ = (
        UniqueConstraint("owner_id", "command", name="uq_flashcard_deck_command"),
        Index("ix_flashcard_deck_owner_created", "owner_id", "created_at", "id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("learners.id"))
    command: Mapped[str] = mapped_column(String(128))
    digest: Mapped[str] = mapped_column(String(64))
    title: Mapped[str | None] = mapped_column(String(120))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


def deck_view(row: FlashcardDeck) -> DeckView:
    if row.title is None:
        raise StorageError(StorageCode.NOT_FOUND)
    return DeckView(id=row.id, title=row.title, created_at=as_utc(row.created_at))


async def owned_deck(session: AsyncSession, owner: UUID, identifier: UUID) -> FlashcardDeck:
    row = await session.scalar(
        select(FlashcardDeck).where(
            FlashcardDeck.owner_id == owner,
            FlashcardDeck.id == identifier,
            FlashcardDeck.title.is_not(None),
        )
    )
    if row is None:
        raise StorageError(StorageCode.NOT_FOUND)
    return row


class DeckRepository(Repository):
    async def create(self, owner: UUID, command: str, body: DeckName) -> DeckView:
        digest = sha256(body.title.encode()).hexdigest()
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            owned = select(FlashcardDeck).where(FlashcardDeck.owner_id == owner)
            prior = await session.scalar(owned.where(FlashcardDeck.command == command))
            if prior is not None:
                if prior.digest != digest:
                    raise StorageError(StorageCode.CONFLICT)
                return deck_view(prior)
            titles = tuple(
                await session.scalars(owned.with_only_columns(FlashcardDeck.title).limit(200))
            )
            if len(titles) >= 200 or sum(title is not None for title in titles) >= 20:
                raise StorageError(StorageCode.CONFLICT)
            row = FlashcardDeck(
                id=uuid4(),
                owner_id=owner,
                command=command,
                digest=digest,
                title=body.title,
                created_at=now(),
            )
            session.add(row)
            return deck_view(row)

    async def list(self, owner: UUID) -> tuple[DeckView, ...]:
        async with self._read() as session:
            rows = await session.scalars(
                select(FlashcardDeck)
                .where(
                    FlashcardDeck.owner_id == owner,
                    FlashcardDeck.title.is_not(None),
                )
                .order_by(FlashcardDeck.created_at.desc(), FlashcardDeck.id.desc())
                .limit(20)
            )
            return tuple(map(deck_view, rows))

    async def rename(self, owner: UUID, identifier: UUID, body: DeckName) -> DeckView:
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            row = await owned_deck(session, owner, identifier)
            row.title = body.title
            return deck_view(row)

    async def delete(self, owner: UUID, identifier: UUID) -> None:
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            row = await owned_deck(session, owner, identifier)
            row.title = None
            await withdraw_cards(session, ManualCard.deck_id == identifier)
            from classroom.storage.card_generation import invalidate_batches

            await invalidate_batches(session, owner, deck=identifier)
