"""One optional presentation profile per learner. No educational backfill."""

import sqlalchemy as sa
from alembic import op

revision = "0024_presentation_preferences"
down_revision = "0023_mock_exam_attempts"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "presentation_preferences",
        sa.Column(
            "owner_id",
            sa.Uuid(),
            sa.ForeignKey("learners.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("revision", sa.Uuid(), nullable=False),
        sa.Column("receipt", sa.String(64), nullable=False),
        sa.Column("settings", sa.JSON(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("presentation_preferences")
