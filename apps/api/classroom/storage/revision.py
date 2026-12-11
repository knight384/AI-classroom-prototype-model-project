"""Read owner-scoped revision totals and recent review events."""

from datetime import UTC, datetime, time, timedelta
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fsrs import Card
from sqlalchemy import case, func, or_, select

from classroom.domain.lesson import DomainModel
from classroom.storage.card_reviews import (
    FSRS_VERSION,
    SCHEDULER,
    FlashcardReview,
    ReviewView,
    newest,
    review_view,
)
from classroom.storage.cards import ManualCard
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.decks import FlashcardDeck
from classroom.storage.repository import Repository, now


class RevisionDeck(DomainModel):
    id: UUID
    title: str
    new_cards: int
    due_now: int
    due_today: int
    overdue: int


class RecentReview(DomainModel):
    deck_title: str
    current_revision: bool
    review: ReviewView


class RevisionSnapshot(DomainModel):
    decks: tuple[RevisionDeck, ...]
    reviewed_today: int
    history: tuple[RecentReview, ...]
    recall_estimate: float | None
    estimated_cards: int


class RevisionRepository(Repository):
    async def summary(self, owner: UUID, timezone: str) -> RevisionSnapshot:
        try:
            zone = ZoneInfo(timezone)
        except (ZoneInfoNotFoundError, ValueError):
            raise StorageError(StorageCode.INVALID_INPUT) from None
        stamp = now()
        local_day = stamp.astimezone(zone).date()
        day_start = datetime.combine(local_day, time.min, zone).astimezone(UTC)
        day_end = datetime.combine(local_day + timedelta(days=1), time.min, zone).astimezone(UTC)

        cards = (
            select(
                ManualCard.id,
                ManualCard.revision,
                FlashcardDeck.id.label("deck_id"),
                FlashcardDeck.title.label("deck_title"),
            )
            .join(FlashcardDeck, ManualCard.deck_id == FlashcardDeck.id)
            .where(
                FlashcardDeck.owner_id == owner,
                FlashcardDeck.title.is_not(None),
                ManualCard.content.is_not(None),
            )
            .subquery()
        )
        latest = (
            newest(cards.c.id, cards.c.revision)
            .with_only_columns(FlashcardReview.id)
            .correlate(cards)
            .scalar_subquery()
        )
        async with self._read() as session:
            due = FlashcardReview.due
            scheduled = await session.execute(
                select(
                    cards.c.deck_id.label("id"),
                    cards.c.deck_title.label("title"),
                    func.sum(case((due.is_(None), 1), else_=0)).label("new_cards"),
                    func.sum(case((or_(due.is_(None), due <= stamp), 1), else_=0)).label("due_now"),
                    func.sum(
                        case((due >= day_start, case((due < day_end, 1), else_=0)), else_=0)
                    ).label("due_today"),
                    func.sum(case((due < day_start, 1), else_=0)).label("overdue"),
                )
                .outerjoin(FlashcardReview, FlashcardReview.id == latest)
                .group_by(cards.c.deck_id, cards.c.deck_title)
                .order_by(cards.c.deck_title, cards.c.deck_id)
            )
            reviews = select(FlashcardReview, cards.c.deck_title, cards.c.revision).join(
                cards, FlashcardReview.card_id == cards.c.id
            )
            history = await session.execute(
                reviews.order_by(
                    FlashcardReview.reviewed_at.desc(), FlashcardReview.id.desc()
                ).limit(20)
            )
            reviewed_today = await session.scalar(
                reviews.with_only_columns(func.count(), maintain_column_froms=True).where(
                    FlashcardReview.reviewed_at >= day_start, FlashcardReview.reviewed_at < day_end
                )
            )
            states = await session.scalars(
                select(FlashcardReview.state)
                .select_from(cards)
                .join(FlashcardReview, FlashcardReview.id == latest)
                .where(FlashcardReview.scheduler_version == FSRS_VERSION)
            )
            probabilities = [
                SCHEDULER.get_card_retrievability(Card.from_dict(state), stamp) for state in states
            ]
            return RevisionSnapshot(
                recall_estimate=sum(probabilities) / len(probabilities) if probabilities else None,
                estimated_cards=len(probabilities),
                decks=tuple(RevisionDeck.model_validate(row) for row in scheduled.mappings()),
                reviewed_today=reviewed_today or 0,
                history=tuple(
                    RecentReview(
                        deck_title=title,
                        current_revision=row.card_revision == revision,
                        review=review_view(row),
                    )
                    for row, title, revision in history
                ),
            )
