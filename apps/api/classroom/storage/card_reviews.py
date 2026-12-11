"""Persist deterministic FSRS reviews under the existing owner write fence."""

from datetime import UTC, datetime
from typing import Literal
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fsrs import Card, Rating, Scheduler
from sqlalchemy import JSON, ForeignKey, Index, String, UniqueConstraint, select
from sqlalchemy.orm import Mapped, mapped_column

from classroom.domain.lesson import DomainModel
from classroom.storage.cards import (
    MAX_CARDS,
    CardRepository,
    CardRevision,
    CardView,
    ManualCard,
    card_view,
)
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.decks import owned_deck
from classroom.storage.models import TIMESTAMP, Base
from classroom.storage.repository import as_utc, now

FSRS_VERSION = "fsrs-6.3.4-defaults-v1"
ReviewRating = Literal["again", "hard", "good", "easy"]
SCHEDULER = Scheduler(enable_fuzzing=False)


class ReviewCommand(CardRevision):
    rating: ReviewRating
    previous_review: UUID | None


class ReviewView(DomainModel):
    id: UUID
    previous_review: UUID | None
    card_revision: int
    rating: ReviewRating
    reviewed_at: datetime
    due: datetime
    scheduler_version: str


class ScheduledCard(DomainModel):
    card: CardView
    review: ReviewView | None
    due_day: str | None
    due_now: bool


class FlashcardReview(Base):
    __tablename__ = "flashcard_reviews"
    __table_args__ = (
        UniqueConstraint("card_id", "command", name="uq_flashcard_review_command"),
        Index("ix_flashcard_review_revision", "card_id", "card_revision", "reviewed_at"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    card_id: Mapped[UUID] = mapped_column(ForeignKey("manual_flashcards.id"))
    card_revision: Mapped[int]
    previous_review: Mapped[UUID | None]
    command: Mapped[str] = mapped_column(String(128))
    rating: Mapped[str] = mapped_column(String(8))
    reviewed_at: Mapped[datetime] = mapped_column(TIMESTAMP)
    due: Mapped[datetime] = mapped_column(TIMESTAMP)
    scheduler_version: Mapped[str] = mapped_column(String(40))
    state: Mapped[dict] = mapped_column(JSON)


def review_view(row: FlashcardReview) -> ReviewView:
    return ReviewView(
        id=row.id,
        previous_review=row.previous_review,
        card_revision=row.card_revision,
        rating=row.rating,
        reviewed_at=as_utc(row.reviewed_at),
        due=as_utc(row.due),
        scheduler_version=row.scheduler_version,
    )


def schedule(card: UUID, rating: ReviewRating, stamp: datetime, state: dict | None) -> Card:
    if stamp.tzinfo is None:
        raise ValueError("Review time must be timezone-aware")
    stamp = stamp.astimezone(UTC)
    prior = Card.from_dict(state) if state else Card(card_id=card.int, due=stamp)
    updated, _ = SCHEDULER.review_card(prior, Rating[rating.capitalize()], stamp)
    return updated


def newest(card: UUID, revision: int):
    return (
        select(FlashcardReview)
        .where(FlashcardReview.card_id == card, FlashcardReview.card_revision == revision)
        .order_by(FlashcardReview.reviewed_at.desc(), FlashcardReview.id.desc())
        .limit(1)
    )


class ReviewRepository(CardRepository):
    async def review(
        self, owner: UUID, deck: UUID, card_id: UUID, command: str, body: ReviewCommand
    ) -> ReviewView:
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.NOT_FOUND)
            await owned_deck(session, owner, deck)
            card = await session.scalar(
                select(ManualCard).where(
                    ManualCard.id == card_id,
                    ManualCard.deck_id == deck,
                    ManualCard.content.is_not(None),
                )
            )
            if card is None:
                raise StorageError(StorageCode.NOT_FOUND)
            prior = await session.scalar(
                select(FlashcardReview).where(
                    FlashcardReview.card_id == card_id,
                    FlashcardReview.command == command,
                )
            )
            if prior is not None:
                if (prior.card_revision, prior.rating, prior.previous_review) != (
                    body.revision,
                    body.rating,
                    body.previous_review,
                ):
                    raise StorageError(StorageCode.CONFLICT)
                return review_view(prior)
            if card.revision != body.revision:
                raise StorageError(StorageCode.CONFLICT)
            latest = await session.scalar(newest(card_id, card.revision))
            if body.previous_review != (latest.id if latest else None):
                raise StorageError(StorageCode.CONFLICT)
            stamp = now()
            if latest and (
                latest.scheduler_version != FSRS_VERSION
                or stamp <= as_utc(latest.reviewed_at)
                or stamp < as_utc(latest.due)
            ):
                raise StorageError(StorageCode.CONFLICT)
            updated = schedule(card_id, body.rating, stamp, latest.state if latest else None)
            row = FlashcardReview(
                id=uuid4(),
                card_id=card_id,
                card_revision=card.revision,
                command=command,
                previous_review=body.previous_review,
                rating=body.rating,
                reviewed_at=stamp,
                due=updated.due,
                scheduler_version=FSRS_VERSION,
                state=updated.to_dict(),
            )
            session.add(row)
            return review_view(row)

    async def queue(self, owner: UUID, deck: UUID, timezone: str) -> tuple[ScheduledCard, ...]:
        try:
            zone = ZoneInfo(timezone)
        except (ZoneInfoNotFoundError, ValueError):
            raise StorageError(StorageCode.INVALID_INPUT) from None
        async with self._read() as session:
            await owned_deck(session, owner, deck)
            cards = await session.scalars(
                select(ManualCard)
                .where(
                    ManualCard.deck_id == deck,
                    ManualCard.content.is_not(None),
                )
                .order_by(ManualCard.id)
                .limit(MAX_CARDS)
            )
            stamp = now()
            result = []
            for card in cards:
                row = await session.scalar(newest(card.id, card.revision))
                review = review_view(row) if row else None
                result.append(
                    ScheduledCard(
                        card=card_view(card),
                        review=review,
                        due_day=review.due.astimezone(zone).date().isoformat() if review else None,
                        due_now=review is None or review.due <= stamp,
                    )
                )
            return tuple(result)
