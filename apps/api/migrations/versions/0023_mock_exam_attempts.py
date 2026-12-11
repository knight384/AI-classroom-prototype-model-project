"""Persist independent timed mock examination attempts."""

import sqlalchemy as sa
from alembic import op

revision = "0023_mock_exam_attempts"
down_revision = "0022_study_checklists"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "mock_exam_attempts",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("owner_id", sa.Uuid(), sa.ForeignKey("learners.id"), nullable=False),
        sa.Column("command", sa.String(128), nullable=False),
        sa.Column("digest", sa.String(64), nullable=False),
        sa.Column("setup", sa.JSON(), nullable=False),
        sa.Column("questions", sa.JSON(), nullable=False),
        sa.Column("answers", sa.JSON(), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("deadline", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("state", sa.String(12), nullable=True),
        sa.Column("submitted_with", sa.String(128), nullable=True),
        sa.Column("submission_digest", sa.String(64), nullable=True),
        sa.UniqueConstraint("owner_id", "command", name="uq_mock_exam_command"),
    )
    op.create_index(
        "ix_mock_exam_owner_started", "mock_exam_attempts", ["owner_id", "started_at", "id"]
    )


def downgrade() -> None:
    op.drop_table("mock_exam_attempts")
