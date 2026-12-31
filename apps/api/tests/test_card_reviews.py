from datetime import UTC, datetime, timedelta, timezone
from uuid import UUID

import pytest
from test_persistence import business_db as business_db

from classroom.storage.card_reviews import schedule


@pytest.mark.parametrize(
    "rating, minutes", [("again", 1), ("hard", 5.5), ("good", 10), ("easy", 11520)]
)
def test_fsrs_is_deterministic_with_a_fixed_clock(rating, minutes):
    card = UUID(int=1)
    time = datetime(2026, 12, 7, 2, tzinfo=UTC)
    first = schedule(card, rating, time, None)
    local_time = time.astimezone(timezone(timedelta(hours=5, minutes=30)))
    assert first.to_dict() == schedule(card, rating, local_time, None).to_dict()
    assert first.due == time + timedelta(minutes=minutes)
    second = schedule(card, "good", first.due, first.to_dict())
    assert second.due > first.due
    assert second.to_dict() == schedule(card, "good", first.due, first.to_dict()).to_dict()


def test_fsrs_rejects_naive_review_time():
    with pytest.raises(ValueError, match="timezone-aware"):
        schedule(UUID(int=1), "good", datetime(2026, 12, 7), None)


def test_review_due_day_dst_and_midnight(business_db, monkeypatch):
    from uuid import uuid4

    from classroom.db_runtime import run_database_task
    from classroom.storage import card_reviews
    from classroom.storage.card_reviews import ReviewCommand, ReviewRepository
    from classroom.storage.cards import CardContent
    from classroom.storage.catalog import CatalogRepository
    from classroom.storage.database import open_business_database
    from classroom.storage.decks import DeckName, DeckRepository

    async def run():
        owner = uuid4()
        async with open_business_database(business_db[1]) as sessions:
            await CatalogRepository(sessions).create_learner(owner)
            deck = await DeckRepository(sessions).create(owner, "boundary", DeckName(title="Time"))
            repo = ReviewRepository(sessions)
            for index, (utc, local) in enumerate(
                [
                    ("2026-03-08T04:59:00", "2026-03-07"),
                    ("2026-03-08T05:00:00", "2026-03-08"),
                    ("2026-03-08T07:00:00", "2026-03-08"),
                    ("2026-03-09T04:00:00", "2026-03-09"),
                    ("2026-11-01T06:00:00", "2026-11-01"),
                    ("2026-11-02T04:59:00", "2026-11-01"),
                    ("2026-11-02T05:00:00", "2026-11-02"),
                ]
            ):
                due = datetime.fromisoformat(utc).replace(tzinfo=UTC)
                stamp = due - timedelta(minutes=10)
                monkeypatch.setattr(card_reviews, "now", lambda at=stamp: at)
                card = await repo.create(
                    owner,
                    deck.id,
                    f"create-{index}",
                    CardContent(kind="formula", prompt=f"Voltage {index}", answer="V = IR"),
                )
                command = ReviewCommand(revision=1, rating="good", previous_review=None)
                event = await repo.review(owner, deck.id, card.id, "rate", command)
                assert event.due == due
                assert await repo.review(owner, deck.id, card.id, "rate", command) == event
                for at, expected in [(due - timedelta(seconds=1), False), (due, True)]:
                    monkeypatch.setattr(card_reviews, "now", lambda moment=at: moment)
                    rows = await repo.queue(owner, deck.id, "America/New_York")
                    entry = next(row for row in rows if row.card.id == card.id)
                    assert entry.due_day == local
                    assert entry.due_now is expected

    run_database_task(run(), postgres=business_db[0] == "postgres")
