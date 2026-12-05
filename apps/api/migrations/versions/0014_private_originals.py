"""Separate private original bytes from document metadata."""

import sqlalchemy as sa
from alembic import op

revision = "0014_private_originals"
down_revision = "0013_office_media_types"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index(
        "uq_study_document_id_owner", "study_documents", ["id", "owner_id"], unique=True
    )
    op.create_table(
        "study_originals",
        sa.Column("document_id", sa.Uuid(), primary_key=True),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("body", sa.LargeBinary(), nullable=False),
        sa.ForeignKeyConstraint(
            ["document_id", "owner_id"],
            ["study_documents.id", "study_documents.owner_id"],
            ondelete="CASCADE",
            name="fk_study_original_document_owner",
        ),
    )
    op.execute("INSERT INTO study_originals SELECT id, owner_id, original FROM study_documents")
    op.drop_column("study_documents", "original")


def downgrade() -> None:
    op.add_column("study_documents", sa.Column("original", sa.LargeBinary(), nullable=True))
    op.execute(
        "UPDATE study_documents SET original = "
        "(SELECT body FROM study_originals WHERE document_id = study_documents.id)"
    )
    op.drop_table("study_originals")
    op.drop_index("uq_study_document_id_owner", table_name="study_documents")
    with op.batch_alter_table("study_documents") as batch:
        batch.alter_column("original", existing_type=sa.LargeBinary(), nullable=False)
