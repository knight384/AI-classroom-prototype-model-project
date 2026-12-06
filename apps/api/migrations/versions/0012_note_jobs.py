"""Persist owner-scoped study-note generation commands."""

import sqlalchemy as sa
from alembic import op

revision = "0012_note_jobs"
down_revision = "0011_tutor_jobs"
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
    replace_constraint("'cleanup','document','tutor','note'")
    op.create_table(
        "note_commands",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("owner_id", sa.Uuid(), sa.ForeignKey("learners.id"), nullable=False),
        sa.Column("key", sa.String(128), nullable=False),
        sa.Column("digest", sa.String(64), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=True),
        sa.UniqueConstraint("owner_id", "key", name="uq_note_command_key"),
    )


def downgrade() -> None:
    op.execute("DELETE FROM jobs WHERE kind = 'note'")
    op.drop_table("note_commands")
    replace_constraint("'cleanup','document','tutor'")
