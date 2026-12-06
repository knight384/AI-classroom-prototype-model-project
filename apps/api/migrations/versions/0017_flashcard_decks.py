"""Persist private flashcard decks and replay receipts."""

import sqlalchemy as sa
from alembic import op

revision = "0017_flashcard_decks"
down_revision = "0016_visual_generation"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "flashcard_decks",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("owner_id", sa.Uuid(), sa.ForeignKey("learners.id"), nullable=False),
        sa.Column("command", sa.String(128), nullable=False),
        sa.Column("digest", sa.String(64), nullable=False),
        sa.Column("title", sa.String(120)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("owner_id", "command", name="uq_flashcard_deck_command"),
    )
    op.create_index(
        "ix_flashcard_deck_owner_created", "flashcard_decks", ["owner_id", "created_at", "id"]
    )


def downgrade() -> None:
    op.drop_table("flashcard_decks")
