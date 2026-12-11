"""Versioned plain-text flashcard contracts and persistence."""

from hashlib import sha256
from typing import Annotated, Literal
from uuid import UUID, uuid4

from pydantic import Field, model_validator
from sqlalchemy import JSON, ForeignKey, Index, String, UniqueConstraint, delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from classroom.domain.lesson import DomainModel, LongText, QuestionText
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.models import Base
from classroom.storage.repository import Repository

MAX_CARDS = 100
MAX_RECEIPTS = 400


class CardContent(DomainModel):
    version: Literal[1] = 1
    kind: Literal["question", "cloze", "formula"]
    prompt: QuestionText
    answer: LongText

    @model_validator(mode="after")
    def validate_cloze(self):
        if self.kind == "cloze" and self.prompt.count("[...]") != 1:
            raise ValueError("A cloze prompt needs exactly one [...] blank")
        return self


class CardRevision(DomainModel):
    revision: Annotated[int, Field(ge=1)]


class CardChange(CardRevision):
    content: CardContent


class DocumentCardCitation(DomainModel):
    passage_id: UUID
    document_id: UUID
    page: Annotated[int, Field(ge=1)]
    offset: Annotated[int, Field(ge=0)]


class CardProvenance(DomainModel):
    source_kind: Literal["topic", "lesson", "documents", "note", "mistake", "misconception"]
    source_id: str
    citation: DocumentCardCitation | None = None
    evidence: Annotated[int, Field(ge=1, le=16)]


class CardView(CardChange):
    provenance: CardProvenance | None = None
    id: UUID


class ManualCard(Base):
    __tablename__ = "manual_flashcards"
    __table_args__ = (
        UniqueConstraint("deck_id", "command", name="uq_manual_card_command"),
        UniqueConstraint("deck_id", "fingerprint", name="uq_manual_card_fingerprint"),
        Index("ix_card_generation", "generation_id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    deck_id: Mapped[UUID] = mapped_column(ForeignKey("flashcard_decks.id"))
    provenance: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))
    generation_id: Mapped[UUID | None]
    command: Mapped[str] = mapped_column(String(128))
    command_digest: Mapped[str] = mapped_column(String(64))
    content: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))
    fingerprint: Mapped[str | None] = mapped_column(String(64))
    revision: Mapped[int]


async def withdraw_cards(session: AsyncSession, *conditions) -> None:
    from classroom.storage.card_reviews import FlashcardReview

    conditions = (*conditions, ManualCard.content.is_not(None))
    await session.execute(
        delete(FlashcardReview).where(
            FlashcardReview.card_id.in_(select(ManualCard.id).where(*conditions))
        )
    )
    await session.execute(
        update(ManualCard)
        .where(*conditions)
        .values(content=None, fingerprint=None, provenance=None, revision=ManualCard.revision + 1)
    )


def card_view(row: ManualCard) -> CardView:
    if row.content is None:
        raise StorageError(StorageCode.NOT_FOUND)
    return CardView(
        id=row.id,
        revision=row.revision,
        content=CardContent.model_validate(row.content),
        provenance=CardProvenance.model_validate(row.provenance) if row.provenance else None,
    )


def fingerprint(content: CardContent) -> str:
    return sha256(content.model_dump_json().encode()).hexdigest()


async def store_card(
    session: AsyncSession,
    deck: UUID,
    command: str,
    content: CardContent,
    *,
    generation_id: UUID | None = None,
    provenance: CardProvenance | None = None,
) -> CardView:
    digest = fingerprint(content)
    cards = select(ManualCard).where(ManualCard.deck_id == deck)
    prior = await session.scalar(cards.where(ManualCard.command == command))
    if prior is not None:
        if prior.command_digest != digest:
            raise StorageError(StorageCode.CONFLICT)
        return card_view(prior)
    digests = tuple(
        await session.scalars(cards.with_only_columns(ManualCard.fingerprint).limit(MAX_RECEIPTS))
    )
    if digest in digests or len(digests) >= MAX_RECEIPTS:
        raise StorageError(StorageCode.CONFLICT)
    if sum(item is not None for item in digests) >= MAX_CARDS:
        raise StorageError(StorageCode.CONFLICT)
    row = ManualCard(
        id=uuid4(),
        generation_id=generation_id,
        provenance=provenance.model_dump(mode="json") if provenance else None,
        deck_id=deck,
        command=command,
        command_digest=digest,
        content=content.model_dump(mode="json"),
        fingerprint=digest,
        revision=1,
    )
    session.add(row)
    return card_view(row)


class CardRepository(Repository):
    async def list(self, owner: UUID, deck: UUID) -> tuple[CardView, ...]:
        from classroom.storage.decks import FlashcardDeck

        async with self._read() as session:
            rows = await session.scalars(
                select(ManualCard)
                .join(FlashcardDeck, FlashcardDeck.id == ManualCard.deck_id)
                .where(
                    FlashcardDeck.id == deck,
                    FlashcardDeck.owner_id == owner,
                    FlashcardDeck.title.is_not(None),
                    ManualCard.content.is_not(None),
                )
                .order_by(ManualCard.id)
                .limit(MAX_CARDS)
            )
            return tuple(map(card_view, rows))

    async def create(self, owner: UUID, deck: UUID, command: str, content: CardContent) -> CardView:
        from classroom.storage.decks import owned_deck

        if command.startswith("generated:"):
            raise StorageError(StorageCode.INVALID_INPUT)
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            await owned_deck(session, owner, deck)
            return await store_card(session, deck, command, content)

    async def _current(
        self, session: AsyncSession, owner: UUID, deck: UUID, card: UUID, revision: int
    ) -> ManualCard:
        from classroom.storage.decks import owned_deck

        await owned_deck(session, owner, deck)
        row = await session.scalar(
            select(ManualCard).where(
                ManualCard.deck_id == deck,
                ManualCard.id == card,
                ManualCard.content.is_not(None),
            )
        )
        if row is None:
            raise StorageError(StorageCode.NOT_FOUND)
        if row.revision != revision:
            raise StorageError(StorageCode.CONFLICT)
        return row

    async def edit(self, owner: UUID, deck: UUID, card: UUID, change: CardChange) -> CardView:
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            row = await self._current(session, owner, deck, card, change.revision)
            if row.fingerprint == fingerprint(change.content):
                return card_view(row)
            row.content = change.content.model_dump(mode="json")
            row.fingerprint = fingerprint(change.content)
            row.revision += 1
            return card_view(row)

    async def delete(self, owner: UUID, deck: UUID, card: UUID, revision: int) -> None:
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            row = await self._current(session, owner, deck, card, revision)
            await withdraw_cards(session, ManualCard.id == row.id)
