"""Allow private document extraction on the existing leased queue."""

import sqlalchemy as sa
from alembic import op

revision = "0010_document_jobs"
down_revision = "0009_document_lifecycle"
branch_labels = None
depends_on = None

LEGACY = (
    "(kind = 'cleanup' AND lesson_id IS NULL) OR "
    "(kind IN ('prepare','resume') AND lesson_id IS NOT NULL)"
)
CURRENT = LEGACY.replace("kind = 'cleanup'", "kind IN ('cleanup','document')")


def replace_constraint(expression: str) -> None:
    sqlite = op.get_bind().dialect.name == "sqlite"
    if sqlite:
        op.execute("CREATE TEMP TABLE saved_job_receipts AS SELECT * FROM idempotency_records")
        op.execute("DELETE FROM idempotency_records")
    with op.batch_alter_table("jobs") as batch:
        batch.drop_constraint("ck_job_kind_lesson", type_="check")
        batch.create_check_constraint("ck_job_kind_lesson", expression)
    if sqlite:
        op.execute("INSERT INTO idempotency_records SELECT * FROM saved_job_receipts")
        op.execute("DROP TABLE saved_job_receipts")


def upgrade() -> None:
    replace_constraint(CURRENT)
    op.create_table(
        "study_upload_commands",
        sa.Column("owner_id", sa.Uuid(), sa.ForeignKey("learners.id"), primary_key=True),
        sa.Column("command_id", sa.Uuid(), primary_key=True),
        sa.Column("digest", sa.String(64), nullable=False),
        sa.Column("document_id", sa.Uuid(), nullable=False),
    )


def downgrade() -> None:
    op.execute(
        "UPDATE study_documents SET status = 'failed' WHERE status IN ('queued','processing')"
    )
    op.execute("DELETE FROM jobs WHERE kind = 'document'")
    op.drop_table("study_upload_commands")
    replace_constraint(LEGACY)
