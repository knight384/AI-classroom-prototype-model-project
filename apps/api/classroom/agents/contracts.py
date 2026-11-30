from typing import Literal
from uuid import NAMESPACE_URL, UUID, uuid5

from pydantic import Field

from classroom.agents.prompts import Prompt
from classroom.domain.assessment import normalized
from classroom.domain.lesson import DomainModel, LearningTopic, LessonExplanation
from classroom.providers.contracts import RequestMetadata


class AgentOutputError(ValueError):
    """The provider returned output inconsistent with the agent contract."""


class AgentExecutionMetadata(DomainModel):
    operation: str
    prompt_version: str
    requests: tuple[RequestMetadata, ...]
    correction_attempts: Literal[0, 1] = 0


class AgentResult[T](DomainModel):
    value: T = Field(repr=False)
    metadata: AgentExecutionMetadata


def result[T](
    value: T, prompt: Prompt, *requests: RequestMetadata, corrected: bool = False
) -> AgentResult[T]:
    return AgentResult(
        value=value,
        metadata=AgentExecutionMetadata(
            operation=prompt.name,
            prompt_version=prompt.version,
            requests=requests,
            correction_attempts=1 if corrected else 0,
        ),
    )


def stable_id(kind: str, topic_id: str, text: str) -> UUID:
    return uuid5(NAMESPACE_URL, f"adaptive-ai-classroom/{kind}/{topic_id}/{normalized(text)}")


def lesson_data(topic: LearningTopic, explanation: LessonExplanation) -> dict[str, object]:
    if explanation.topic_id != topic.id:
        raise ValueError("Explanation belongs to a different topic")
    return {"topic": topic.title, "explanation": explanation.text}


def checked_count(count: int) -> int:
    if type(count) is not int or not 1 <= count <= 5:
        raise ValueError("Requested count must be an integer from 1 to 5")
    return count
