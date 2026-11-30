"""Create the Phase 2D business assessment and memory schema."""

import sqlalchemy as sa
from alembic import op

revision = "0002_student_memory"
down_revision = "0001_foundation"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "concepts",
        sa.Column("id", sa.String(length=64), nullable=False),
        sa.Column("label", sa.String(length=240), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "learners",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("memory_epoch", sa.Integer(), server_default="0", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("memory_epoch >= 0", name="ck_learner_epoch"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "topics",
        sa.Column("id", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=240), nullable=False),
        sa.Column("catalog_version", sa.String(length=32), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "lessons",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("topic_id", sa.String(length=64), nullable=False),
        sa.Column("memory_epoch", sa.Integer(), nullable=False),
        sa.Column("context_digest", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("graph_version", sa.Integer(), nullable=False),
        sa.Column("checkpoint_cleanup_pending", sa.Boolean(), nullable=False),
        sa.Column("checkpoint_purged_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "status IN ('created','published','submitted','completed','invalidated')",
            name="ck_lesson_status",
        ),
        sa.ForeignKeyConstraint(
            ["owner_id"],
            ["learners.id"],
        ),
        sa.ForeignKeyConstraint(
            ["topic_id"],
            ["topics.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("id", "owner_id", "memory_epoch", name="uq_lesson_owner_epoch"),
        sa.UniqueConstraint("id", "owner_id", "topic_id", name="uq_lesson_owner_topic"),
    )
    op.create_index(
        "ix_lessons_owner_cleanup",
        "lessons",
        ["owner_id", "checkpoint_cleanup_pending"],
        unique=False,
    )
    op.create_index("ix_lessons_owner_created", "lessons", ["owner_id", "created_at"], unique=False)
    op.create_table(
        "topic_concepts",
        sa.Column("topic_id", sa.String(length=64), nullable=False),
        sa.Column("concept_id", sa.String(length=64), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.CheckConstraint("position >= 0", name="ck_topic_concept_position"),
        sa.ForeignKeyConstraint(
            ["concept_id"],
            ["concepts.id"],
        ),
        sa.ForeignKeyConstraint(
            ["topic_id"],
            ["topics.id"],
        ),
        sa.PrimaryKeyConstraint("topic_id", "concept_id"),
        sa.UniqueConstraint("topic_id", "position", name="uq_topic_concept_position"),
    )
    op.create_table(
        "quizzes",
        sa.Column("lesson_id", sa.Uuid(), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("topic_id", sa.String(length=64), nullable=False),
        sa.Column("learner_content", sa.JSON(), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["lesson_id", "owner_id", "topic_id"],
            ["lessons.id", "lessons.owner_id", "lessons.topic_id"],
            name="fk_quiz_owned_lesson",
        ),
        sa.PrimaryKeyConstraint("lesson_id"),
        sa.UniqueConstraint("lesson_id", "owner_id", "topic_id", name="uq_quiz_owner_topic"),
        sa.UniqueConstraint("lesson_id", "owner_id", name="uq_quiz_owner"),
    )
    op.create_table(
        "questions",
        sa.Column("lesson_id", sa.Uuid(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("topic_id", sa.String(length=64), nullable=False),
        sa.Column("concept_id", sa.String(length=64), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("stem", sa.String(length=500), nullable=False),
        sa.Column("options", sa.JSON(), nullable=False),
        sa.Column("correct_option_id", sa.String(length=1), nullable=False),
        sa.CheckConstraint("correct_option_id IN ('A','B','C','D')", name="ck_question_key"),
        sa.CheckConstraint("position BETWEEN 0 AND 4", name="ck_question_position"),
        sa.ForeignKeyConstraint(
            ["lesson_id", "owner_id", "topic_id"],
            ["quizzes.lesson_id", "quizzes.owner_id", "quizzes.topic_id"],
            name="fk_question_owned_quiz",
        ),
        sa.ForeignKeyConstraint(
            ["topic_id", "concept_id"],
            ["topic_concepts.topic_id", "topic_concepts.concept_id"],
            name="fk_question_reviewed_concept",
        ),
        sa.PrimaryKeyConstraint("lesson_id", "id"),
        sa.UniqueConstraint("lesson_id", "id", "concept_id", name="uq_question_concept"),
        sa.UniqueConstraint("lesson_id", "position", name="uq_question_position"),
    )
    op.create_table(
        "submissions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("lesson_id", sa.Uuid(), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("accepted_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["lesson_id", "owner_id"],
            ["quizzes.lesson_id", "quizzes.owner_id"],
            name="fk_submission_owned_quiz",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("id", "lesson_id", "owner_id", name="uq_submission_owner_lesson"),
        sa.UniqueConstraint("lesson_id", name="uq_submission_lesson"),
    )
    op.create_table(
        "answers",
        sa.Column("submission_id", sa.Uuid(), nullable=False),
        sa.Column("question_id", sa.Uuid(), nullable=False),
        sa.Column("lesson_id", sa.Uuid(), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("selected_option_id", sa.String(length=1), nullable=False),
        sa.Column("is_correct", sa.Boolean(), nullable=False),
        sa.CheckConstraint("selected_option_id IN ('A','B','C','D')", name="ck_answer_option"),
        sa.ForeignKeyConstraint(
            ["lesson_id", "question_id"],
            ["questions.lesson_id", "questions.id"],
            name="fk_answer_quiz_question",
        ),
        sa.ForeignKeyConstraint(
            ["submission_id", "lesson_id", "owner_id"],
            ["submissions.id", "submissions.lesson_id", "submissions.owner_id"],
            name="fk_answer_owned_submission",
        ),
        sa.PrimaryKeyConstraint("submission_id", "question_id"),
        sa.UniqueConstraint(
            "submission_id", "question_id", "lesson_id", "owner_id", name="uq_answer_evidence"
        ),
    )
    op.create_table(
        "assessments",
        sa.Column("submission_id", sa.Uuid(), nullable=False),
        sa.Column("lesson_id", sa.Uuid(), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("correct_count", sa.Integer(), nullable=False),
        sa.Column("total_count", sa.Integer(), nullable=False),
        sa.Column("feedback_status", sa.String(length=16), nullable=False),
        sa.Column("feedback", sa.JSON(), nullable=False),
        sa.Column("feedback_failure", sa.JSON(), nullable=True),
        sa.Column("graded_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "feedback_status IN ('pending','available','unavailable','not_needed','cleared')",
            name="ck_assessment_feedback",
        ),
        sa.CheckConstraint(
            "total_count BETWEEN 1 AND 5 AND correct_count BETWEEN 0 AND total_count",
            name="ck_assessment_score",
        ),
        sa.ForeignKeyConstraint(
            ["submission_id", "lesson_id", "owner_id"],
            ["submissions.id", "submissions.lesson_id", "submissions.owner_id"],
            name="fk_assessment_owned_submission",
        ),
        sa.PrimaryKeyConstraint("submission_id"),
        sa.UniqueConstraint("lesson_id", name="uq_assessment_lesson"),
    )
    op.create_table(
        "memory_observations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("lesson_id", sa.Uuid(), nullable=False),
        sa.Column("submission_id", sa.Uuid(), nullable=False),
        sa.Column("question_id", sa.Uuid(), nullable=False),
        sa.Column("concept_id", sa.String(length=64), nullable=False),
        sa.Column("memory_epoch", sa.Integer(), nullable=False),
        sa.Column("note", sa.String(length=500), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("model_id", sa.String(length=150), nullable=True),
        sa.Column("prompt_version", sa.String(length=32), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "(status = 'unresolved' AND resolved_at IS NULL) OR "
            "(status = 'resolved' AND resolved_at IS NOT NULL)",
            name="ck_memory_status",
        ),
        sa.ForeignKeyConstraint(
            ["lesson_id", "owner_id", "memory_epoch"],
            ["lessons.id", "lessons.owner_id", "lessons.memory_epoch"],
            name="fk_memory_owned_epoch",
        ),
        sa.ForeignKeyConstraint(
            ["lesson_id", "question_id", "concept_id"],
            ["questions.lesson_id", "questions.id", "questions.concept_id"],
            name="fk_memory_question_concept",
        ),
        sa.ForeignKeyConstraint(
            ["submission_id", "question_id", "lesson_id", "owner_id"],
            [
                "answers.submission_id",
                "answers.question_id",
                "answers.lesson_id",
                "answers.owner_id",
            ],
            name="fk_memory_owned_evidence",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "id", "owner_id", "concept_id", "memory_epoch", name="uq_memory_target"
        ),
        sa.UniqueConstraint("submission_id", "question_id", name="uq_memory_evidence"),
    )
    op.create_index(
        "ix_memory_recall",
        "memory_observations",
        ["owner_id", "memory_epoch", "status", "concept_id", "created_at", "id"],
        unique=False,
    )
    op.create_table(
        "retest_targets",
        sa.Column("lesson_id", sa.Uuid(), nullable=False),
        sa.Column("question_id", sa.Uuid(), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("observation_id", sa.Uuid(), nullable=False),
        sa.Column("concept_id", sa.String(length=64), nullable=False),
        sa.Column("memory_epoch", sa.Integer(), nullable=False),
        sa.Column("resolution_submission_id", sa.Uuid(), nullable=True),
        sa.ForeignKeyConstraint(
            ["lesson_id", "owner_id", "memory_epoch"],
            ["lessons.id", "lessons.owner_id", "lessons.memory_epoch"],
            name="fk_retest_owned_epoch",
        ),
        sa.ForeignKeyConstraint(
            ["lesson_id", "question_id", "concept_id"],
            ["questions.lesson_id", "questions.id", "questions.concept_id"],
            name="fk_retest_concept",
        ),
        sa.ForeignKeyConstraint(
            ["observation_id", "owner_id", "concept_id", "memory_epoch"],
            [
                "memory_observations.id",
                "memory_observations.owner_id",
                "memory_observations.concept_id",
                "memory_observations.memory_epoch",
            ],
            name="fk_retest_observation",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["resolution_submission_id", "question_id", "lesson_id", "owner_id"],
            [
                "answers.submission_id",
                "answers.question_id",
                "answers.lesson_id",
                "answers.owner_id",
            ],
            name="fk_retest_correct_evidence",
        ),
        sa.PrimaryKeyConstraint("lesson_id", "question_id"),
    )


def downgrade() -> None:
    op.drop_table("retest_targets")
    op.drop_index("ix_memory_recall", table_name="memory_observations")
    op.drop_table("memory_observations")
    op.drop_table("assessments")
    op.drop_table("answers")
    op.drop_table("submissions")
    op.drop_table("questions")
    op.drop_table("quizzes")
    op.drop_table("topic_concepts")
    op.drop_index("ix_lessons_owner_created", table_name="lessons")
    op.drop_index("ix_lessons_owner_cleanup", table_name="lessons")
    op.drop_table("lessons")
    op.drop_table("topics")
    op.drop_table("learners")
    op.drop_table("concepts")
