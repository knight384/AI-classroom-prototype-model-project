"""Persist private versioned examination goals."""

import sqlalchemy as sa
from alembic import op

revision = "0021_examination_goals"
down_revision = "0020_flashcard_reviews"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "examination_goals",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("owner_id", sa.Uuid(), sa.ForeignKey("learners.id"), nullable=False),
        sa.Column("command", sa.String(128), nullable=False),
        sa.Column("digest", sa.String(64), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("goal", sa.JSON(), nullable=True),
        sa.UniqueConstraint("owner_id", "command", name="uq_examination_goal_command"),
    )
    op.create_index("ix_examination_goal_owner", "examination_goals", ["owner_id", "id"])


def downgrade() -> None:
    op.drop_table("examination_goals")
