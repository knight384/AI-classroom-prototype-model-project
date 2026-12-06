"""Create versioned owner-scoped manual cards."""

import sqlalchemy as sa
from alembic import op

revision = "0018_manual_flashcards"
down_revision = "0017_flashcard_decks"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "manual_flashcards",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("deck_id", sa.Uuid(), sa.ForeignKey("flashcard_decks.id"), nullable=False),
        sa.Column("command", sa.String(128), nullable=False),
        sa.Column("command_digest", sa.String(64), nullable=False),
        sa.Column("content", sa.JSON(), nullable=True),
        sa.Column("fingerprint", sa.String(64), nullable=True),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.UniqueConstraint("deck_id", "command", name="uq_manual_card_command"),
        sa.UniqueConstraint("deck_id", "fingerprint", name="uq_manual_card_fingerprint"),
    )


def downgrade() -> None:
    op.drop_table("manual_flashcards")
