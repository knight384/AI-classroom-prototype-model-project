"""Add the local learner account status without replacing the owned table."""

from alembic import op

revision = "0003_learner_status"
down_revision = "0002_student_memory"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "ALTER TABLE learners ADD COLUMN account_status VARCHAR(8) DEFAULT 'active' NOT NULL "
        "CONSTRAINT ck_learner_account_status CHECK (account_status IN ('active', 'inactive'))"
    )


def downgrade() -> None:
    if op.get_bind().dialect.name == "postgresql":
        op.drop_constraint("ck_learner_account_status", "learners", type_="check")
    op.drop_column("learners", "account_status")
