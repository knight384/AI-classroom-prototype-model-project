"""Persist assessment gates and support scoped command accounting."""

import sqlalchemy as sa
from alembic import op

revision = "0005_classroom_transport"
down_revision = "0004_background_jobs"
branch_labels = None
depends_on = None


def _retry_constraint(include_retry: bool) -> None:
    allowed = (
        "'prepare','resume','cleanup','retry'" if include_retry else "'prepare','resume','cleanup'"
    )
    with op.batch_alter_table("idempotency_records") as batch:
        batch.drop_constraint("ck_receipt_operation", type_="check")
        batch.create_check_constraint("ck_receipt_operation", f"operation IN ({allowed})")


def upgrade() -> None:
    op.add_column("quizzes", sa.Column("gate_id", sa.Uuid(), nullable=True))
    op.add_column(
        "quizzes", sa.Column("gate_expires_at", sa.DateTime(timezone=True), nullable=True)
    )
    _retry_constraint(True)
    op.create_index("ix_receipts_owner_time", "idempotency_records", ["owner_id", "created_at"])
    op.create_index(
        "ix_memory_owner_page",
        "memory_observations",
        ["owner_id", "memory_epoch", "created_at", "id"],
    )


def downgrade() -> None:
    op.drop_index("ix_memory_owner_page", table_name="memory_observations")
    op.drop_index("ix_receipts_owner_time", table_name="idempotency_records")
    # Jobs and accepted assessments remain authoritative after removing retry receipts.
    op.execute("DELETE FROM idempotency_records WHERE operation = 'retry'")
    _retry_constraint(False)
    op.drop_column("quizzes", "gate_expires_at")
    op.drop_column("quizzes", "gate_id")
