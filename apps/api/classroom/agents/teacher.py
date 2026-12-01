from pydantic import Field, ValidationError

from classroom.agents import prompts
from classroom.agents.contracts import (
    AgentOutputError,
    AgentResult,
    checked_count,
    lesson_data,
    result,
)
from classroom.domain.lesson import (
    ClassmateDoubt,
    DomainModel,
    DoubtAnswerText,
    LearningTopic,
    LessonExplanation,
    StudentLearningContext,
    TeacherDoubtResponse,
)
from classroom.providers.contracts import LLMProvider


class IndexedAnswer(DomainModel):
    index: int = Field(ge=1, le=5)
    answer: DoubtAnswerText


class DoubtAnswers(DomainModel):
    answers: tuple[IndexedAnswer, ...] = Field(min_length=1, max_length=5)


class TeacherAgent:
    def __init__(self, provider: LLMProvider) -> None:
        self._provider = provider

    async def explain(self, context: StudentLearningContext) -> AgentResult[LessonExplanation]:
        prompt = (
            prompts.ADAPTIVE_TEACH
            if context.adaptive_recall and context.relevant_misconceptions
            else prompts.TEACH
        )
        reply = await self._provider.generate_text(
            prompt.request(
                topic=context.topic.title,
                concepts=[concept.label for concept in context.topic.concepts],
                previous_misconceptions=[
                    note.model_dump() for note in context.relevant_misconceptions
                ],
            )
        )
        try:
            explanation = LessonExplanation(topic_id=context.topic.id, text=reply.value)
        except ValidationError:
            raise AgentOutputError("Teacher returned an invalid explanation") from None
        return result(explanation, prompt, reply.metadata)

    async def answer_doubts(
        self,
        topic: LearningTopic,
        explanation: LessonExplanation,
        doubts: tuple[ClassmateDoubt, ...],
    ) -> AgentResult[tuple[TeacherDoubtResponse, ...]]:
        checked_count(len(doubts))
        if len({doubt.id for doubt in doubts}) != len(doubts):
            raise ValueError("Doubt identifiers must be unique")
        reply = await self._provider.generate_structured(
            prompts.ANSWER_DOUBTS.request(
                **lesson_data(topic, explanation),
                doubts=[
                    {"index": index, "text": doubt.text} for index, doubt in enumerate(doubts, 1)
                ],
            ),
            DoubtAnswers,
        )
        answers = {item.index: item.answer for item in reply.value.answers}
        if len(reply.value.answers) != len(doubts) or set(answers) != set(
            range(1, len(doubts) + 1)
        ):
            raise AgentOutputError("Teacher must answer every doubt exactly once")
        mapped = tuple(
            TeacherDoubtResponse(doubt_id=doubt.id, answer=answers[index])
            for index, doubt in enumerate(doubts, 1)
        )
        return result(mapped, prompts.ANSWER_DOUBTS, reply.metadata)
