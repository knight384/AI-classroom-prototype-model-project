"""Persist source-bound visual generation commands on the existing queue."""

import sqlalchemy as sa
from alembic import op

revision = "0016_visual_generation"
down_revision = "0015_saved_visuals"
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
    replace_constraint("'cleanup','document','tutor','note','visual'")
    op.add_column("saved_visuals", sa.Column("source", sa.JSON(), nullable=True))
    op.add_column("saved_visuals", sa.Column("digest", sa.String(64), nullable=True))


def downgrade() -> None:
    op.execute("DELETE FROM jobs WHERE kind = 'visual'")
    op.execute("DELETE FROM saved_visuals WHERE digest IS NOT NULL")
    op.drop_column("saved_visuals", "digest")
    op.drop_column("saved_visuals", "source")
    replace_constraint("'cleanup','document','tutor','note'")
