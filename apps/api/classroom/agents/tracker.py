from typing import Annotated

from pydantic import Field, model_validator

from classroom.agents import prompts
from classroom.agents.contracts import AgentExecutionMetadata, AgentOutputError, result
from classroom.domain.assessment import (
    InternalQuiz,
    MisconceptionObservation,
    QuizScore,
    StudentAnswer,
    grade_quiz,
)
from classroom.domain.lesson import DomainModel, QuestionText
from classroom.providers.contracts import LLMProvider

QuestionReference = Annotated[str, Field(pattern=r"^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$")]


class ObservationDraft(DomainModel):
    question_id: QuestionReference
    possible_misconception: QuestionText
    correction: QuestionText

    @model_validator(mode="after")
    def check_word_limit(self):
        if len(self.possible_misconception.split()) + len(self.correction.split()) > 30:
            raise ValueError("Observation exceeds 30 words")
        return self


class ObservationBatch(DomainModel):
    observations: tuple[ObservationDraft, ...] = Field(min_length=1, max_length=5)


class AssessmentResult(DomainModel):
    score: QuizScore
    observations: tuple[MisconceptionObservation, ...]
    metadata: AgentExecutionMetadata | None = None


class TrackerAgent:
    def __init__(self, provider: LLMProvider) -> None:
        self._provider = provider

    @staticmethod
    def grade(quiz: InternalQuiz, answers: tuple[StudentAnswer, ...]) -> QuizScore:
        return grade_quiz(quiz, answers)

    async def assess(
        self, quiz: InternalQuiz, answers: tuple[StudentAnswer, ...]
    ) -> AssessmentResult:
        return await self.analyze(self.grade(quiz, answers))

    async def analyze(self, score: QuizScore) -> AssessmentResult:
        wrong = {str(item.question_id): item for item in score.results if not item.is_correct}
        if not wrong:
            return AssessmentResult(score=score, observations=())
        reply = await self._provider.generate_structured(
            prompts.TRACK.request(
                incorrect=[
                    {
                        "question_id": question_id,
                        "question": item.stem,
                        "concept_id": item.concept_id,
                        "chosen": item.selected_option.model_dump(),
                        "designated_correct": item.correct_option.model_dump(),
                    }
                    for question_id, item in wrong.items()
                ]
            ),
            ObservationBatch,
        )
        drafts = {item.question_id: item for item in reply.value.observations}
        if len(reply.value.observations) != len(wrong) or drafts.keys() != wrong.keys():
            raise AgentOutputError("Tracker must return one observation per incorrect answer")
        observations = tuple(
            MisconceptionObservation(
                evidence=item,
                possible_misconception=drafts[question_id].possible_misconception,
                correction=drafts[question_id].correction,
            )
            for question_id, item in wrong.items()
        )
        metadata = result(observations, prompts.TRACK, reply.metadata).metadata
        return AssessmentResult(score=score, observations=observations, metadata=metadata)
