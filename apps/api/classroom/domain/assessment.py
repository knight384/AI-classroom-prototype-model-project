import re
import unicodedata
from difflib import SequenceMatcher
from enum import StrEnum
from itertools import combinations
from typing import Literal, Self
from uuid import UUID

from pydantic import Field, computed_field, model_validator

from classroom.domain.lesson import ConceptIdentifier, DomainModel, QuestionText, ShortText


class OptionId(StrEnum):
    A = "A"
    B = "B"
    C = "C"
    D = "D"


def normalized(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold()
    return " ".join(re.findall(r"[^\W_]+", text, flags=re.UNICODE))


def similar(left: str, right: str) -> bool:
    a, b = normalized(left), normalized(right)
    return a == b or (
        min(len(a), len(b)) >= 24 and SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.90
    )


def normalized_option(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold()
    return " ".join(text.split()).rstrip(".?!").rstrip()


def reused_retest(
    stem: str, options: tuple[str, ...], original_stem: str, original_options: tuple[str, ...]
) -> bool:
    return similar(stem, original_stem) or (
        {normalized_option(text) for text in options}
        == {normalized_option(text) for text in original_options}
    )


class QuizOption(DomainModel):
    id: OptionId
    text: ShortText


class LearnerQuestion(DomainModel):
    id: UUID
    concept_id: ConceptIdentifier
    stem: QuestionText
    options: tuple[QuizOption, ...] = Field(min_length=4, max_length=4)

    @model_validator(mode="after")
    def distinct_options(self) -> Self:
        if {option.id for option in self.options} != set(OptionId):
            raise ValueError("Option identifiers must be A, B, C and D exactly once")
        texts = [normalized_option(option.text) for option in self.options]
        if not all(texts) or len(set(texts)) != len(texts):
            raise ValueError("Options must be distinct")
        return self


class QuizAnswerKey(DomainModel):
    correct_option_id: OptionId


class QuizQuestion(DomainModel):
    learner: LearnerQuestion
    answer_key: QuizAnswerKey

    def option(self, option_id: OptionId) -> QuizOption:
        return next(option for option in self.learner.options if option.id == option_id)


class LearnerQuiz(DomainModel):
    topic_id: ConceptIdentifier
    questions: tuple[LearnerQuestion, ...] = Field(min_length=1, max_length=5)


class InternalQuiz(DomainModel):
    topic_id: ConceptIdentifier
    questions: tuple[QuizQuestion, ...] = Field(min_length=1, max_length=5)

    @model_validator(mode="after")
    def distinct_questions(self) -> Self:
        items = [question.learner for question in self.questions]
        if len({item.id for item in items}) != len(items):
            raise ValueError("Question identifiers must be unique")
        if not all(normalized(item.stem) for item in items) or any(
            similar(left.stem, right.stem) for left, right in combinations(items, 2)
        ):
            raise ValueError("Questions must contain distinct stems")
        return self

    def for_learner(self) -> LearnerQuiz:
        return LearnerQuiz(
            topic_id=self.topic_id, questions=tuple(question.learner for question in self.questions)
        )


class StudentAnswer(DomainModel):
    question_id: UUID
    selected_option_id: OptionId


class GradedQuestionResult(DomainModel):
    question_id: UUID
    concept_id: ConceptIdentifier
    stem: QuestionText
    selected_option: QuizOption
    correct_option: QuizOption

    @computed_field
    @property
    def is_correct(self) -> bool:
        return self.selected_option.id == self.correct_option.id


class QuizScore(DomainModel):
    results: tuple[GradedQuestionResult, ...] = Field(min_length=1, max_length=5)

    @computed_field
    @property
    def correct_count(self) -> int:
        return sum(item.is_correct for item in self.results)

    @computed_field
    @property
    def total_count(self) -> int:
        return len(self.results)


class MisconceptionObservation(DomainModel):
    evidence: GradedQuestionResult
    possible_misconception: QuestionText
    correction: QuestionText
    status: Literal["inferred"] = "inferred"


class SubmissionError(ValueError):
    """Submission does not match the private quiz."""


def validate_submission(
    quiz: InternalQuiz, answers: tuple[StudentAnswer, ...]
) -> tuple[StudentAnswer, ...]:
    expected = {item.learner.id for item in quiz.questions}
    submitted = {answer.question_id: answer for answer in answers}
    if len(submitted) != len(answers):
        raise SubmissionError("Duplicate submitted question identifiers")
    if set(submitted) - expected:
        raise SubmissionError("Unknown submitted question identifiers")
    if expected - set(submitted):
        raise SubmissionError("Missing answers")
    return tuple(submitted[item.learner.id] for item in quiz.questions)


def grade_quiz(quiz: InternalQuiz, answers: tuple[StudentAnswer, ...]) -> QuizScore:
    accepted = validate_submission(quiz, answers)
    return QuizScore(
        results=tuple(
            GradedQuestionResult(
                question_id=item.learner.id,
                concept_id=item.learner.concept_id,
                stem=item.learner.stem,
                selected_option=item.option(answer.selected_option_id),
                correct_option=item.option(item.answer_key.correct_option_id),
            )
            for item, answer in zip(quiz.questions, accepted, strict=True)
        )
    )
