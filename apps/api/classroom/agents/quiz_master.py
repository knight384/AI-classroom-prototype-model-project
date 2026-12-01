from collections.abc import Callable
from typing import Literal

from pydantic import Field, ValidationError

from classroom.agents import prompts
from classroom.agents.contracts import (
    AgentOutputError,
    AgentResult,
    checked_count,
    lesson_data,
    result,
    stable_id,
)
from classroom.domain.assessment import (
    InternalQuiz,
    LearnerQuestion,
    OptionId,
    QuizAnswerKey,
    QuizOption,
    QuizQuestion,
    reused_retest,
)
from classroom.domain.lesson import (
    ConceptIdentifier,
    DomainModel,
    LessonExplanation,
    QuestionText,
    ShortText,
    StudentLearningContext,
)
from classroom.providers.contracts import LLMProvider, Outcome, ProviderError, RequestMetadata

# An injected factual validator can reject a structurally valid quiz before publication.
type QuizQualityGate = Callable[[InternalQuiz], bool]
CORRECTABLE = {
    Outcome.INVALID_JSON,
    Outcome.SCHEMA_VALIDATION,
    Outcome.EMPTY_RESPONSE,
    Outcome.INCOMPLETE_RESPONSE,
}


class QuestionDraft(DomainModel):
    concept_id: ConceptIdentifier
    stem: QuestionText
    options: tuple[ShortText, ...] = Field(min_length=4, max_length=4)
    correct: Literal["A", "B", "C", "D"]


class QuizDraft(DomainModel):
    questions: tuple[QuestionDraft, ...] = Field(min_length=1, max_length=5)


def _assemble(
    draft: QuizDraft, context: StudentLearningContext, count: int, target: str | None
) -> InternalQuiz:
    ids = {concept.id for concept in context.topic.concepts}
    items = draft.questions
    if len(items) != count or any(item.concept_id not in ids for item in items):
        raise AgentOutputError("Quiz count or concept identifiers are invalid")
    if target and items[0].concept_id != target:
        raise AgentOutputError("Question one must address the selected retest concept")
    primary = context.adaptive_recall.primary_target if context.adaptive_recall else None
    if primary and reused_retest(
        items[0].stem, items[0].options, primary.original_stem, primary.original_options
    ):
        raise AgentOutputError("Question one must use fresh retest evidence")
    try:
        return InternalQuiz(
            topic_id=context.topic.id,
            questions=tuple(
                QuizQuestion(
                    learner=LearnerQuestion(
                        id=stable_id("question", context.topic.id, item.stem),
                        concept_id=item.concept_id,
                        stem=item.stem,
                        options=tuple(
                            QuizOption(id=option_id, text=text)
                            for option_id, text in zip(OptionId, item.options, strict=True)
                        ),
                    ),
                    answer_key=QuizAnswerKey(correct_option_id=OptionId(item.correct)),
                )
                for item in items
            ),
        )
    except ValidationError:
        raise AgentOutputError("Quiz contains duplicate or invalid questions or options") from None


class QuizMasterAgent:
    def __init__(self, provider: LLMProvider, *, quality_gate: QuizQualityGate | None = None):
        self._provider = provider
        self._quality_gate = quality_gate

    async def generate(
        self, context: StudentLearningContext, explanation: LessonExplanation, *, count: int = 3
    ) -> AgentResult[InternalQuiz]:
        previous = context.relevant_misconceptions
        retest = previous[0] if previous else None
        primary = context.adaptive_recall.primary_target if context.adaptive_recall else None
        prompt = prompts.ADAPTIVE_QUIZ if primary else prompts.QUIZ
        reference = retest.model_dump() if retest else None
        if primary and reference is not None:
            reference = {
                **reference,
                "previous_stem": primary.original_stem,
                "previous_options": primary.original_options,
            }
        data = {
            **lesson_data(context.topic, explanation),
            "concepts": [concept.model_dump() for concept in context.topic.concepts],
            "retest": reference,
            "count": checked_count(count),
        }
        requests: list[RequestMetadata] = []
        correction = False
        while True:
            try:
                reply = await self._provider.generate_structured(
                    prompt.request(**data, correction_requested=correction), QuizDraft
                )
                requests.append(reply.metadata)
                quiz = _assemble(reply.value, context, count, retest.concept_id if retest else None)
            except ProviderError as exc:
                if correction or exc.outcome not in CORRECTABLE:
                    raise
                if exc.metadata is not None:
                    requests.append(exc.metadata)
            except AgentOutputError:
                if correction:
                    raise
            else:
                if self._quality_gate is not None and not self._quality_gate(quiz):
                    raise AgentOutputError("Quiz failed its configured quality gate")
                return result(quiz, prompt, *requests, corrected=correction)
            correction = True
