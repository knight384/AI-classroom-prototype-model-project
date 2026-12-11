"""Persist owner-scoped flashcard generation batches."""

import sqlalchemy as sa
from alembic import op

revision = "0019_flashcard_generation"
down_revision = "0018_manual_flashcards"
branch_labels = None
depends_on = None


def replace_constraint(kinds: str) -> None:
    # SQLite rebuilds the queue table. Preserve the receipts that reference it.
    sqlite = op.get_bind().dialect.name == "sqlite"
    if sqlite:
        op.execute("CREATE TEMP TABLE saved_job_receipts AS SELECT * FROM idempotency_records")
        op.execute("DELETE FROM idempotency_records")
    with op.batch_alter_table("jobs") as batch:
        batch.drop_constraint("ck_job_kind_lesson", type_="check")
        batch.create_check_constraint(
            "ck_job_kind_lesson",
            f"(kind IN ({kinds}) AND lesson_id IS NULL) OR "
            "(kind IN ('prepare','resume') AND lesson_id IS NOT NULL)",
        )
    if sqlite:
        op.execute("INSERT INTO idempotency_records SELECT * FROM saved_job_receipts")
        op.execute("DROP TABLE saved_job_receipts")


def upgrade() -> None:
    replace_constraint("'cleanup','document','tutor','note','visual','flashcard'")
    op.create_table(
        "flashcard_generations",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("owner_id", sa.Uuid(), sa.ForeignKey("learners.id"), nullable=False),
        sa.Column("deck_id", sa.Uuid(), sa.ForeignKey("flashcard_decks.id"), nullable=False),
        sa.Column("command_hash", sa.String(64), nullable=False),
        sa.Column("request_hash", sa.String(64), nullable=False),
        sa.Column("source", sa.JSON(), nullable=True),
        sa.Column("review", sa.JSON(), nullable=True),
        sa.UniqueConstraint("owner_id", "command_hash", name="uq_flashcard_generation_command"),
    )
    op.add_column("manual_flashcards", sa.Column("generation_id", sa.Uuid(), nullable=True))
    op.add_column("manual_flashcards", sa.Column("provenance", sa.JSON(), nullable=True))
    op.create_index("ix_card_generation", "manual_flashcards", ["generation_id"])


def downgrade() -> None:
    op.drop_index("ix_card_generation", table_name="manual_flashcards")
    op.drop_column("manual_flashcards", "provenance")
    op.drop_column("manual_flashcards", "generation_id")
    op.drop_table("flashcard_generations")
    op.execute("DELETE FROM jobs WHERE kind = 'flashcard'")
    replace_constraint("'cleanup','document','tutor','note','visual'")
