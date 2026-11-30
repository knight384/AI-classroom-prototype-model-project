import unicodedata
from typing import Annotated
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints

ConceptIdentifier = Annotated[
    str, StringConstraints(pattern=r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$", max_length=64)
]


class DomainModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)


def checked_text(text: str) -> str:
    if any(unicodedata.category(char) in {"Cc", "Cf"} and char not in "\n\t" for char in text):
        raise ValueError("Text contains disallowed control characters")
    return text


def word_limit(text: str, limit: int) -> str:
    if len(text.split()) > limit:
        raise ValueError("Text exceeds the word limit")
    return text


ShortText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=240),
    AfterValidator(checked_text),
]
QuestionText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=500),
    AfterValidator(checked_text),
]
LongText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=1800),
    AfterValidator(checked_text),
]
LessonText = Annotated[LongText, AfterValidator(lambda value: word_limit(value, 180))]
DoubtAnswerText = Annotated[QuestionText, AfterValidator(lambda value: word_limit(value, 50))]


class Concept(DomainModel):
    id: ConceptIdentifier
    label: ShortText


class LearningTopic(DomainModel):
    id: ConceptIdentifier
    title: ShortText
    concepts: tuple[Concept, ...] = Field(min_length=1, max_length=12)

    def model_post_init(self, __context) -> None:
        if len({concept.id for concept in self.concepts}) != len(self.concepts):
            raise ValueError("Concept identifiers must be unique")


class PreviousMisconception(DomainModel):
    concept_id: ConceptIdentifier
    note: QuestionText


class StudentLearningContext(DomainModel):
    topic: LearningTopic
    previous_misconceptions: tuple[PreviousMisconception, ...] = Field(default=(), max_length=3)

    @property
    def relevant_misconceptions(self) -> tuple[PreviousMisconception, ...]:
        concept_ids = {concept.id for concept in self.topic.concepts}
        return tuple(
            note for note in self.previous_misconceptions if note.concept_id in concept_ids
        )


class LessonExplanation(DomainModel):
    topic_id: ConceptIdentifier
    text: LessonText


class ClassmateDoubt(DomainModel):
    id: UUID
    text: QuestionText


class TeacherDoubtResponse(DomainModel):
    doubt_id: UUID
    answer: DoubtAnswerText
