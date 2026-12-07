from datetime import UTC, datetime, timedelta, timezone
from uuid import UUID

import pytest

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
