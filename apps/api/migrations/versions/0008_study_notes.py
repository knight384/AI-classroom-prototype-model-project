"""Persist private notes with a separate learner-authored text field."""

import sqlalchemy as sa
from alembic import op

revision = "0008_study_notes"
down_revision = "0007_private_tutor"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "study_notes",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("owner_id", sa.Uuid(), sa.ForeignKey("learners.id"), nullable=False),
        sa.Column("command", sa.String(128), nullable=False),
        sa.Column("source", sa.JSON(), nullable=False),
        sa.Column("title", sa.String(120), nullable=True),
        sa.Column("learner_text", sa.Text(), nullable=False),
        sa.Column("generated", sa.JSON(), nullable=True),
        sa.Column("sources", sa.JSON(), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("deleted", sa.Boolean(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("owner_id", "command", name="uq_study_note_command"),
    )
    op.create_index("ix_study_notes_owner", "study_notes", ["owner_id", "updated_at", "id"])


def downgrade() -> None:
    op.drop_table("study_notes")
