"""Persist private study checklists for saved examination goals."""

import sqlalchemy as sa
from alembic import op

revision = "0022_study_checklists"
down_revision = "0021_examination_goals"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "study_checklists",
        sa.Column("goal_id", sa.Uuid(), sa.ForeignKey("examination_goals.id"), primary_key=True),
        sa.Column("checklist_id", sa.Uuid(), nullable=False),
        sa.Column("goal_revision", sa.Integer(), nullable=False),
        sa.Column("memory_epoch", sa.Integer(), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("tasks", sa.JSON(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("study_checklists")
