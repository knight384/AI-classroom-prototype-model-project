from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field, StringConstraints

from classroom.domain.lesson import ConceptIdentifier, DomainModel
from classroom.tutor_contracts import Title, TutorCitation

Line = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]
Lines = Annotated[tuple[Line, ...], Field(max_length=6)]


class DocumentNoteSource(DomainModel):
    kind: Literal["documents"]
    documents: tuple[UUID, ...] = Field(min_length=1, max_length=5)
    focus: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


class LessonNoteSource(DomainModel):
    kind: Literal["lesson"]
    lesson: UUID


class TopicNoteSource(DomainModel):
    kind: Literal["topic"]
    topic: ConceptIdentifier


NoteSource = Annotated[
    DocumentNoteSource | LessonNoteSource | TopicNoteSource, Field(discriminator="kind")
]


class GeneratedNote(DomainModel):
    title: Title
    summary: Line
    definitions: Lines
    formulas: Lines
    examples: Lines
    mistakes: Lines
    revision_questions: Lines
    citations: tuple[Annotated[int, Field(strict=True, ge=1, le=6)], ...] = Field(
        default=(), max_length=6
    )


class NoteEdit(DomainModel):
    revision: Annotated[int, Field(ge=1)]
    title: Title
    learner_text: Annotated[str, StringConstraints(max_length=6000)]


class NoteView(DomainModel):
    id: UUID
    title: str
    revision: int
    learner_text: str
    generated: GeneratedNote | None
    sources: tuple[TutorCitation, ...]
    withdrawn: bool


class NoteSummary(DomainModel):
    id: UUID
    title: str
    withdrawn: bool


class NoteExport(DomainModel):
    text: str
