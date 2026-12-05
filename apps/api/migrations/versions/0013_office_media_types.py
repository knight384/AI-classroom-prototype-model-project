"""Allow validated Office media types in the private document catalog."""

import sqlalchemy as sa
from alembic import op

revision = "0013_office_media_types"
down_revision = "0012_note_jobs"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("study_documents") as batch:
        batch.alter_column("media_type", existing_type=sa.String(24), type_=sa.String(96))


def downgrade() -> None:
    # Refuse to downgrade while any document uses a format the old API cannot serve.
    result = op.get_bind().execute(
        sa.text(
            "SELECT COUNT(*) FROM study_documents "
            "WHERE media_type NOT IN ('text/plain','application/pdf')"
        )
    )
    if result.scalar_one():
        raise RuntimeError("Cannot downgrade with Office documents in the private catalog")
    with op.batch_alter_table("study_documents") as batch:
        batch.alter_column("media_type", existing_type=sa.String(96), type_=sa.String(24))
