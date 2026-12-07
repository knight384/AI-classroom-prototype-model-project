"""Store append-only flashcard review events and versioned FSRS snapshots."""

import sqlalchemy as sa
from alembic import op

revision = "0020_flashcard_reviews"
down_revision = "0019_flashcard_generation"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "flashcard_reviews",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("card_id", sa.Uuid(), sa.ForeignKey("manual_flashcards.id"), nullable=False),
        sa.Column("card_revision", sa.Integer(), nullable=False),
        sa.Column("previous_review", sa.Uuid(), nullable=True),
        sa.Column("command", sa.String(128), nullable=False),
        sa.Column("rating", sa.String(8), nullable=False),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("due", sa.DateTime(timezone=True), nullable=False),
        sa.Column("scheduler_version", sa.String(40), nullable=False),
        sa.Column("state", sa.JSON(), nullable=False),
        sa.UniqueConstraint("card_id", "command", name="uq_flashcard_review_command"),
    )
    op.create_index(
        "ix_flashcard_review_revision",
        "flashcard_reviews",
        ["card_id", "card_revision", "reviewed_at"],
    )


def downgrade() -> None:
    op.drop_table("flashcard_reviews")
