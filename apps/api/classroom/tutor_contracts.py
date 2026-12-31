from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import AfterValidator, Field, PrivateAttr, StringConstraints, field_validator

from classroom.characters.collections import Key
from classroom.characters.collections import select as select_guide
from classroom.characters.registry import CharacterId, Style
from classroom.domain.lesson import DomainModel, checked_text
from classroom.job_contracts import JobState

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Question = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


class ConversationTitle(DomainModel):
    title: Title


class TutorGuide(DomainModel):
    collection: Key
    id: Key


Mode = Literal[
    "direct", "socratic", "hint", "predict", "simpler", "deeper", "example", "check", "clarify"
]


class TeachingSnapshot(DomainModel):
    method: CharacterId
    version: Literal["1.0"]
    style: Style


class TutorQuestion(DomainModel):
    _snapshot: TeachingSnapshot | None = PrivateAttr(default=None)
    mode: Mode | None = None
    guide: TutorGuide | None = None

    @field_validator("guide")
    @classmethod
    def available(cls, value: TutorGuide | None) -> TutorGuide | None:
        if value:
            select_guide(value.collection, value.id)
        return value

    question: Question
    documents: tuple[UUID, ...] = Field(default=(), max_length=5)


class GeneratedAnswer(DomainModel):
    conflicting: bool = Field(default=False, strict=True)
    insufficient: bool = Field(default=False, strict=True)
    answer: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=3000),
        AfterValidator(checked_text),
    ]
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
    profile_version: str | None = Field(default=None, exclude_if=lambda value: value is None)
    mode: Mode | None = Field(default=None, exclude_if=lambda value: value is None)
    guide: TutorGuide | None = Field(default=None, exclude_if=lambda ref: ref is None)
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
