"""durable background jobs."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004_background_jobs"
down_revision: str | Sequence[str] | None = "0003_learner_status"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "jobs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("operation_id", sa.Uuid(), nullable=False),
        sa.Column("lesson_id", sa.Uuid(), nullable=True),
        sa.Column("memory_epoch", sa.Integer(), nullable=False),
        sa.Column("kind", sa.String(length=12), nullable=False),
        sa.Column("state", sa.String(length=20), nullable=False),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("max_attempts", sa.Integer(), nullable=False),
        sa.Column("lease_owner", sa.String(length=64), nullable=True),
        sa.Column("lease_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("generation", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("failure", sa.String(length=40), nullable=True),
        sa.CheckConstraint(
            "(kind = 'cleanup' AND lesson_id IS NULL) OR "
            "(kind IN ('prepare','resume') AND lesson_id IS NOT NULL)",
            name="ck_job_kind_lesson",
        ),
        sa.CheckConstraint(
            "(state = 'running' AND lease_owner IS NOT NULL AND lease_until IS NOT NULL) OR "
            "(state <> 'running' AND lease_owner IS NULL AND lease_until IS NULL)",
            name="ck_job_lease",
        ),
        sa.CheckConstraint(
            "state IN ('queued','running','succeeded','failed','recovery_required')",
            name="ck_job_state",
        ),
        sa.CheckConstraint(
            "attempts >= 0 AND attempts <= max_attempts AND max_attempts BETWEEN 1 AND 20 "
            "AND generation >= attempts AND memory_epoch >= 0",
            name="ck_job_counters",
        ),
        sa.ForeignKeyConstraint(
            ["lesson_id", "owner_id", "memory_epoch"],
            ["lessons.id", "lessons.owner_id", "lessons.memory_epoch"],
            name="fk_job_owned_lesson",
        ),
        sa.ForeignKeyConstraint(
            ["owner_id"],
            ["learners.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("id", "owner_id", name="uq_job_owner"),
        sa.UniqueConstraint("owner_id", "kind", "operation_id", name="uq_job_operation"),
    )
    op.create_index("ix_jobs_expiry", "jobs", ["state", "lease_until"], unique=False)
    op.create_index("ix_jobs_owner_state", "jobs", ["owner_id", "state"], unique=False)
    op.create_index(
        "ix_jobs_schedule", "jobs", ["state", "scheduled_at", "created_at", "id"], unique=False
    )
    op.create_table(
        "idempotency_records",
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("operation", sa.String(length=12), nullable=False),
        sa.Column("scope", sa.String(length=36), nullable=False),
        sa.Column("token_digest", sa.String(length=64), nullable=False),
        sa.Column("request_digest", sa.String(length=64), nullable=False),
        sa.Column("job_id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "operation IN ('prepare','resume','cleanup')", name="ck_receipt_operation"
        ),
        sa.ForeignKeyConstraint(
            ["job_id", "owner_id"], ["jobs.id", "jobs.owner_id"], name="fk_receipt_owned_job"
        ),
        sa.PrimaryKeyConstraint("owner_id", "operation", "scope", "token_digest"),
    )
    op.create_index(
        "ix_receipts_job_owner", "idempotency_records", ["job_id", "owner_id"], unique=False
    )


def downgrade() -> None:
    op.drop_index("ix_receipts_job_owner", table_name="idempotency_records")
    op.drop_table("idempotency_records")
    op.drop_index("ix_jobs_schedule", table_name="jobs")
    op.drop_index("ix_jobs_owner_state", table_name="jobs")
    op.drop_index("ix_jobs_expiry", table_name="jobs")
    op.drop_table("jobs")
