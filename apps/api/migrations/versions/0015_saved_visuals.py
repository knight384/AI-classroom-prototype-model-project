"""Persist owner-scoped saved visual scenes."""

import sqlalchemy as sa
from alembic import op

revision = "0015_saved_visuals"
down_revision = "0014_private_originals"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "saved_visuals",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("owner_id", sa.Uuid(), sa.ForeignKey("learners.id"), nullable=False),
        sa.Column("command", sa.String(128), nullable=False),
        sa.Column("topic_id", sa.String(100), nullable=False),
        sa.Column("scene", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("deleted", sa.Boolean(), nullable=False),
        sa.UniqueConstraint("owner_id", "command", name="uq_saved_visual_command"),
    )
    op.create_index(
        "ix_saved_visual_owner_created", "saved_visuals", ["owner_id", "created_at", "id"]
    )


def downgrade() -> None:
    op.drop_table("saved_visuals")
