from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import Field, StringConstraints

from classroom.domain.lesson import DomainModel
from classroom.job_contracts import JobState

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Question = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


class ConversationTitle(DomainModel):
    title: Title


class TutorQuestion(DomainModel):
    question: Question
    documents: tuple[UUID, ...] = Field(default=(), max_length=5)


class GeneratedAnswer(DomainModel):
    answer: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=3000)]
    citations: tuple[Annotated[int, Field(strict=True, ge=1, le=6)], ...] = Field(
        default=(), max_length=6
    )


class TutorCitation(DomainModel):
    id: UUID
    document_id: UUID
    document_name: str
    page: int
    offset: int
    text: str


class TutorTurn(DomainModel):
    question: str
    answer: str | None
    citations: tuple[TutorCitation, ...] = ()
    withdrawn: bool = False


class ConversationSummary(DomainModel):
    id: UUID
    title: str
    updated_at: datetime


class ConversationDetail(ConversationSummary):
    turns: tuple[TutorTurn, ...]


class TutorJobView(DomainModel):
    id: UUID
    state: JobState
