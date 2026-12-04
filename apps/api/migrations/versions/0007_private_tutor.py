"""Store owner-scoped tutor conversations independently of classroom evidence."""

import sqlalchemy as sa
from alembic import op

revision = "0007_private_tutor"
down_revision = "0006_private_study_documents"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "tutor_conversations",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("owner_id", sa.Uuid(), sa.ForeignKey("learners.id"), nullable=False),
        sa.Column("title", sa.String(120), nullable=False),
        sa.Column("turns", sa.JSON(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index(
        "ix_tutor_owner_updated", "tutor_conversations", ["owner_id", "updated_at", "id"]
    )


def downgrade() -> None:
    op.drop_table("tutor_conversations")
