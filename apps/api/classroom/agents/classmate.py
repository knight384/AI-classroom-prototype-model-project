from itertools import combinations

from pydantic import Field

from classroom.agents import prompts
from classroom.agents.contracts import (
    AgentOutputError,
    AgentResult,
    checked_count,
    lesson_data,
    result,
    stable_id,
)
from classroom.domain.assessment import normalized, similar
from classroom.domain.lesson import (
    ClassmateDoubt,
    DomainModel,
    LearningTopic,
    LessonExplanation,
    QuestionText,
)
from classroom.providers.contracts import LLMProvider


class DoubtDraft(DomainModel):
    doubts: tuple[QuestionText, ...] = Field(min_length=1, max_length=5)


class ClassmateAgent:
    def __init__(self, provider: LLMProvider) -> None:
        self._provider = provider

    async def generate(
        self, topic: LearningTopic, explanation: LessonExplanation, *, count: int = 2
    ) -> AgentResult[tuple[ClassmateDoubt, ...]]:
        reply = await self._provider.generate_structured(
            prompts.ASK_DOUBTS.request(
                **lesson_data(topic, explanation), count=checked_count(count)
            ),
            DoubtDraft,
        )
        doubts = reply.value.doubts
        if (
            len(doubts) != count
            or not all(normalized(text) for text in doubts)
            or any(similar(left, right) for left, right in combinations(doubts, 2))
        ):
            raise AgentOutputError("Classmate must return the requested number of distinct doubts")
        value = tuple(
            ClassmateDoubt(id=stable_id("doubt", topic.id, text), text=text) for text in doubts
        )
        return result(value, prompts.ASK_DOUBTS, reply.metadata)
