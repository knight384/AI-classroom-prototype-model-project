from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

TIMESTAMP = DateTime(timezone=True)


class Base(DeclarativeBase):
    pass


class Job(Base):
    __tablename__ = "jobs"
    __table_args__ = (
        UniqueConstraint("id", "owner_id", name="uq_job_owner"),
        UniqueConstraint("owner_id", "kind", "operation_id", name="uq_job_operation"),
        ForeignKeyConstraint(
            ["lesson_id", "owner_id", "memory_epoch"],
            ["lessons.id", "lessons.owner_id", "lessons.memory_epoch"],
            name="fk_job_owned_lesson",
        ),
        CheckConstraint(
            "(kind IN ('cleanup','document','tutor','note','visual','flashcard') "
            "AND lesson_id IS NULL) OR "
            "(kind IN ('prepare','resume') AND lesson_id IS NOT NULL)",
            name="ck_job_kind_lesson",
        ),
        CheckConstraint(
            "state IN ('queued','running','succeeded','failed','recovery_required')",
            name="ck_job_state",
        ),
        CheckConstraint(
            "(state = 'running' AND lease_owner IS NOT NULL AND lease_until IS NOT NULL) OR "
            "(state <> 'running' AND lease_owner IS NULL AND lease_until IS NULL)",
            name="ck_job_lease",
        ),
        CheckConstraint(
            "attempts >= 0 AND attempts <= max_attempts AND max_attempts BETWEEN 1 AND 20 "
            "AND generation >= attempts AND memory_epoch >= 0",
            name="ck_job_counters",
        ),
        Index("ix_jobs_schedule", "state", "scheduled_at", "created_at", "id"),
        Index("ix_jobs_expiry", "state", "lease_until"),
        Index("ix_jobs_owner_state", "owner_id", "state"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("learners.id"))
    operation_id: Mapped[UUID]
    lesson_id: Mapped[UUID | None]
    memory_epoch: Mapped[int]
    kind: Mapped[str] = mapped_column(String(12))
    state: Mapped[str] = mapped_column(String(20))
    scheduled_at: Mapped[datetime] = mapped_column(TIMESTAMP)
    attempts: Mapped[int]
    max_attempts: Mapped[int]
    lease_owner: Mapped[str | None] = mapped_column(String(64))
    lease_until: Mapped[datetime | None] = mapped_column(TIMESTAMP)
    generation: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP)
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP)
    failure: Mapped[str | None] = mapped_column(String(40))


class IdempotencyRecord(Base):
    __tablename__ = "idempotency_records"
    __table_args__ = (
        ForeignKeyConstraint(
            ["job_id", "owner_id"], ["jobs.id", "jobs.owner_id"], name="fk_receipt_owned_job"
        ),
        CheckConstraint(
            "operation IN ('prepare','resume','cleanup','retry')", name="ck_receipt_operation"
        ),
        Index("ix_receipts_job_owner", "job_id", "owner_id"),
        Index("ix_receipts_owner_time", "owner_id", "created_at"),
    )

    owner_id: Mapped[UUID] = mapped_column(primary_key=True)
    operation: Mapped[str] = mapped_column(String(12), primary_key=True)
    scope: Mapped[str] = mapped_column(String(36), primary_key=True)
    token_digest: Mapped[str] = mapped_column(String(64), primary_key=True)
    request_digest: Mapped[str] = mapped_column(String(64))
    job_id: Mapped[UUID]
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP)
    expires_at: Mapped[datetime | None] = mapped_column(TIMESTAMP)


class Learner(Base):
    __tablename__ = "learners"
    __table_args__ = (CheckConstraint("memory_epoch >= 0", name="ck_learner_epoch"),)

    id: Mapped[UUID] = mapped_column(primary_key=True)
    memory_epoch: Mapped[int] = mapped_column(default=0, server_default="0")
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP)
    account_status: Mapped[str] = mapped_column(
        String(8),
        CheckConstraint(
            "account_status IN ('active', 'inactive')", name="ck_learner_account_status"
        ),
        server_default="active",
    )


class PresentationPreference(Base):
    __tablename__ = "presentation_preferences"
    owner_id: Mapped[UUID] = mapped_column(
        ForeignKey("learners.id", ondelete="CASCADE"), primary_key=True
    )
    revision: Mapped[UUID] = mapped_column()
    receipt: Mapped[str] = mapped_column(String(64))
    settings: Mapped[dict] = mapped_column(JSON)


class Topic(Base):
    __tablename__ = "topics"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    title: Mapped[str] = mapped_column(String(240))
    catalog_version: Mapped[str] = mapped_column(String(32))


class Concept(Base):
    __tablename__ = "concepts"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    label: Mapped[str] = mapped_column(String(240))


class TopicConcept(Base):
    __tablename__ = "topic_concepts"
    __table_args__ = (
        UniqueConstraint("topic_id", "position", name="uq_topic_concept_position"),
        CheckConstraint("position >= 0", name="ck_topic_concept_position"),
    )

    topic_id: Mapped[str] = mapped_column(ForeignKey("topics.id"), primary_key=True)
    concept_id: Mapped[str] = mapped_column(ForeignKey("concepts.id"), primary_key=True)
    position: Mapped[int]


class Lesson(Base):
    __tablename__ = "lessons"
    __table_args__ = (
        UniqueConstraint("id", "owner_id", "topic_id", name="uq_lesson_owner_topic"),
        UniqueConstraint("id", "owner_id", "memory_epoch", name="uq_lesson_owner_epoch"),
        CheckConstraint(
            "status IN ('created','published','submitted','completed','invalidated')",
            name="ck_lesson_status",
        ),
        Index("ix_lessons_owner_created", "owner_id", "created_at"),
        Index("ix_lessons_owner_cleanup", "owner_id", "checkpoint_cleanup_pending"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("learners.id"))
    topic_id: Mapped[str] = mapped_column(ForeignKey("topics.id"))
    memory_epoch: Mapped[int]
    context_digest: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(16))
    graph_version: Mapped[int]
    checkpoint_cleanup_pending: Mapped[bool] = mapped_column(default=False)
    checkpoint_purged_at: Mapped[datetime | None] = mapped_column(TIMESTAMP)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP)
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP)


class Quiz(Base):
    __tablename__ = "quizzes"
    __table_args__ = (
        ForeignKeyConstraint(
            ["lesson_id", "owner_id", "topic_id"],
            ["lessons.id", "lessons.owner_id", "lessons.topic_id"],
            name="fk_quiz_owned_lesson",
        ),
        UniqueConstraint("lesson_id", "owner_id", "topic_id", name="uq_quiz_owner_topic"),
        UniqueConstraint("lesson_id", "owner_id", name="uq_quiz_owner"),
    )

    lesson_id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID]
    topic_id: Mapped[str] = mapped_column(String(64))
    learner_content: Mapped[dict] = mapped_column(JSON)
    published_at: Mapped[datetime] = mapped_column(TIMESTAMP)
    gate_id: Mapped[UUID | None]
    gate_expires_at: Mapped[datetime | None] = mapped_column(TIMESTAMP)


class Question(Base):
    __tablename__ = "questions"
    __table_args__ = (
        ForeignKeyConstraint(
            ["lesson_id", "owner_id", "topic_id"],
            ["quizzes.lesson_id", "quizzes.owner_id", "quizzes.topic_id"],
            name="fk_question_owned_quiz",
        ),
        ForeignKeyConstraint(
            ["topic_id", "concept_id"],
            ["topic_concepts.topic_id", "topic_concepts.concept_id"],
            name="fk_question_reviewed_concept",
        ),
        UniqueConstraint("lesson_id", "id", "concept_id", name="uq_question_concept"),
        UniqueConstraint("lesson_id", "position", name="uq_question_position"),
        CheckConstraint("position BETWEEN 0 AND 4", name="ck_question_position"),
        CheckConstraint("correct_option_id IN ('A','B','C','D')", name="ck_question_key"),
    )

    lesson_id: Mapped[UUID] = mapped_column(primary_key=True)
    id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID]
    topic_id: Mapped[str] = mapped_column(String(64))
    concept_id: Mapped[str] = mapped_column(String(64))
    position: Mapped[int]
    stem: Mapped[str] = mapped_column(String(500))
    options: Mapped[list] = mapped_column(JSON)
    correct_option_id: Mapped[str] = mapped_column(String(1))


class Submission(Base):
    __tablename__ = "submissions"
    __table_args__ = (
        ForeignKeyConstraint(
            ["lesson_id", "owner_id"],
            ["quizzes.lesson_id", "quizzes.owner_id"],
            name="fk_submission_owned_quiz",
        ),
        UniqueConstraint("lesson_id", name="uq_submission_lesson"),
        UniqueConstraint("id", "lesson_id", "owner_id", name="uq_submission_owner_lesson"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    lesson_id: Mapped[UUID]
    owner_id: Mapped[UUID]
    accepted_at: Mapped[datetime] = mapped_column(TIMESTAMP)


class Answer(Base):
    __tablename__ = "answers"
    __table_args__ = (
        ForeignKeyConstraint(
            ["submission_id", "lesson_id", "owner_id"],
            ["submissions.id", "submissions.lesson_id", "submissions.owner_id"],
            name="fk_answer_owned_submission",
        ),
        ForeignKeyConstraint(
            ["lesson_id", "question_id"],
            ["questions.lesson_id", "questions.id"],
            name="fk_answer_quiz_question",
        ),
        UniqueConstraint(
            "submission_id", "question_id", "lesson_id", "owner_id", name="uq_answer_evidence"
        ),
        CheckConstraint("selected_option_id IN ('A','B','C','D')", name="ck_answer_option"),
    )

    submission_id: Mapped[UUID] = mapped_column(primary_key=True)
    question_id: Mapped[UUID] = mapped_column(primary_key=True)
    lesson_id: Mapped[UUID]
    owner_id: Mapped[UUID]
    selected_option_id: Mapped[str] = mapped_column(String(1))
    is_correct: Mapped[bool]


class Assessment(Base):
    __tablename__ = "assessments"
    __table_args__ = (
        ForeignKeyConstraint(
            ["submission_id", "lesson_id", "owner_id"],
            ["submissions.id", "submissions.lesson_id", "submissions.owner_id"],
            name="fk_assessment_owned_submission",
        ),
        UniqueConstraint("lesson_id", name="uq_assessment_lesson"),
        CheckConstraint(
            "total_count BETWEEN 1 AND 5 AND correct_count BETWEEN 0 AND total_count",
            name="ck_assessment_score",
        ),
        CheckConstraint(
            "feedback_status IN ('pending','available','unavailable','not_needed','cleared')",
            name="ck_assessment_feedback",
        ),
    )

    submission_id: Mapped[UUID] = mapped_column(primary_key=True)
    lesson_id: Mapped[UUID]
    owner_id: Mapped[UUID]
    correct_count: Mapped[int]
    total_count: Mapped[int]
    feedback_status: Mapped[str] = mapped_column(String(16))
    feedback: Mapped[list] = mapped_column(JSON)
    feedback_failure: Mapped[dict | None] = mapped_column(JSON)
    graded_at: Mapped[datetime] = mapped_column(TIMESTAMP)
    completed_at: Mapped[datetime | None] = mapped_column(TIMESTAMP)


class Observation(Base):
    __tablename__ = "memory_observations"
    __table_args__ = (
        Index("ix_memory_owner_page", "owner_id", "memory_epoch", "created_at", "id"),
        ForeignKeyConstraint(
            ["lesson_id", "owner_id", "memory_epoch"],
            ["lessons.id", "lessons.owner_id", "lessons.memory_epoch"],
            name="fk_memory_owned_epoch",
        ),
        ForeignKeyConstraint(
            ["submission_id", "question_id", "lesson_id", "owner_id"],
            [
                "answers.submission_id",
                "answers.question_id",
                "answers.lesson_id",
                "answers.owner_id",
            ],
            name="fk_memory_owned_evidence",
        ),
        ForeignKeyConstraint(
            ["lesson_id", "question_id", "concept_id"],
            ["questions.lesson_id", "questions.id", "questions.concept_id"],
            name="fk_memory_question_concept",
        ),
        UniqueConstraint("submission_id", "question_id", name="uq_memory_evidence"),
        UniqueConstraint("id", "owner_id", "concept_id", "memory_epoch", name="uq_memory_target"),
        CheckConstraint(
            "(status = 'unresolved' AND resolved_at IS NULL) OR "
            "(status = 'resolved' AND resolved_at IS NOT NULL)",
            name="ck_memory_status",
        ),
        Index(
            "ix_memory_recall",
            "owner_id",
            "memory_epoch",
            "status",
            "concept_id",
            "created_at",
            "id",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID]
    lesson_id: Mapped[UUID]
    submission_id: Mapped[UUID]
    question_id: Mapped[UUID]
    concept_id: Mapped[str] = mapped_column(String(64))
    memory_epoch: Mapped[int]
    note: Mapped[str] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(16))
    model_id: Mapped[str | None] = mapped_column(String(150))
    prompt_version: Mapped[str | None] = mapped_column(String(32))
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP)
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP)
    resolved_at: Mapped[datetime | None] = mapped_column(TIMESTAMP)


class RetestTarget(Base):
    __tablename__ = "retest_targets"
    __table_args__ = (
        ForeignKeyConstraint(
            ["observation_id", "owner_id", "concept_id", "memory_epoch"],
            [
                "memory_observations.id",
                "memory_observations.owner_id",
                "memory_observations.concept_id",
                "memory_observations.memory_epoch",
            ],
            ondelete="CASCADE",
            name="fk_retest_observation",
        ),
        ForeignKeyConstraint(
            ["lesson_id", "owner_id", "memory_epoch"],
            ["lessons.id", "lessons.owner_id", "lessons.memory_epoch"],
            name="fk_retest_owned_epoch",
        ),
        ForeignKeyConstraint(
            ["lesson_id", "question_id", "concept_id"],
            ["questions.lesson_id", "questions.id", "questions.concept_id"],
            name="fk_retest_concept",
        ),
        ForeignKeyConstraint(
            ["resolution_submission_id", "question_id", "lesson_id", "owner_id"],
            [
                "answers.submission_id",
                "answers.question_id",
                "answers.lesson_id",
                "answers.owner_id",
            ],
            name="fk_retest_correct_evidence",
        ),
    )

    lesson_id: Mapped[UUID] = mapped_column(primary_key=True)
    question_id: Mapped[UUID] = mapped_column(primary_key=True)
    owner_id: Mapped[UUID]
    observation_id: Mapped[UUID]
    concept_id: Mapped[str] = mapped_column(String(64))
    memory_epoch: Mapped[int]
    resolution_submission_id: Mapped[UUID | None]
