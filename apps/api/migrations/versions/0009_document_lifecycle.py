"""Add persisted lifecycle metadata to private study documents."""

import sqlalchemy as sa
from alembic import op

revision = "0009_document_lifecycle"
down_revision = "0008_study_notes"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "study_documents",
        sa.Column(
            "status",
            sa.String(12),
            sa.CheckConstraint(
                "status IN ('queued','processing','ready','failed')",
                name="ck_study_document_status",
            ),
            nullable=False,
            server_default="ready",
        ),
    )


def downgrade() -> None:
    op.drop_column("study_documents", "status")
