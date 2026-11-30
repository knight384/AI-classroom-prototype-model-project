"""Establish the business schema revision before domain tables are introduced."""

revision = "0001_foundation"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """The foundation schema consists of Alembic revision bookkeeping."""


def downgrade() -> None:
    """The foundation revision owns no application tables."""
