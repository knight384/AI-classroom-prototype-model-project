"""Store bounded private study documents and their text pages."""

import sqlalchemy as sa
from alembic import op

revision = "0006_private_study_documents"
down_revision = "0005_classroom_transport"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "study_documents",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("owner_id", sa.Uuid(), sa.ForeignKey("learners.id"), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("media_type", sa.String(24), nullable=False),
        sa.Column("digest", sa.String(64), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("page_count", sa.Integer(), nullable=False),
        sa.Column("original", sa.LargeBinary(), nullable=False),
        sa.Column("pages", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("owner_id", "digest", name="uq_study_owner_digest"),
    )
    op.create_index("ix_study_owner_created", "study_documents", ["owner_id", "created_at", "id"])


def downgrade() -> None:
    op.drop_table("study_documents")
