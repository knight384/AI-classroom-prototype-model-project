import json
from unittest.mock import AsyncMock

import pytest
from pydantic import ValidationError

from classroom.domain.lesson import LearningTopic, LessonExplanation
from classroom.providers.contracts import GenerationResult, Outcome, ProviderError, RequestMetadata


@pytest.fixture
def classroom_topic():
    return LearningTopic(
        id="ohms-law",
        title="Ohm's law",
        concepts=(
            {"id": "current", "label": "Current"},
            {"id": "resistance", "label": "Resistance"},
            {"id": "voltage", "label": "Voltage"},
        ),
    )


@pytest.fixture
def explanation(classroom_topic):
    return LessonExplanation(
        topic_id=classroom_topic.id,
        text="For a fixed resistance, a larger voltage causes a larger current. V = I × R.",
    )


@pytest.fixture
def quiz_payload():
    return {
        "questions": [
            {
                "concept_id": "current",
                "stem": "What happens to current if voltage doubles at fixed resistance?",
                "options": ["It doubles", "It halves", "No change", "It becomes zero"],
                "correct": "A",
            },
            {
                "concept_id": "resistance",
                "stem": "Which wire opposes the flow of charge more strongly?",
                "options": ["One ohm", "Five ohms", "Zero ohms", "Half an ohm"],
                "correct": "B",
            },
            {
                "concept_id": "voltage",
                "stem": "What voltage drives three amperes through a two-ohm resistor?",
                "options": ["One volt", "Two volts", "Six volts", "Three volts"],
                "correct": "C",
            },
        ]
    }


@pytest.fixture
def fake_provider():
    def build(*outputs):
        pending = iter(outputs)

        def response(value):
            return GenerationResult(
                value=value,
                metadata=RequestMetadata(
                    provider="test",
                    model="synthetic",
                    request_id="test-request",
                    duration_seconds=0,
                    retry_count=0,
                    outcome=Outcome.SUCCESS,
                ),
            )

        async def generate_text(_request):
            value = next(pending)
            if isinstance(value, Exception):
                raise value
            return response(value)

        async def generate_structured(_request, output_model):
            value = next(pending)
            if isinstance(value, Exception):
                raise value
            try:
                return response(
                    output_model.model_validate_json(json.dumps(value), strict=True, extra="forbid")
                )
            except ValidationError:
                raise ProviderError(Outcome.SCHEMA_VALIDATION) from None

        return AsyncMock(
            generate_text=AsyncMock(side_effect=generate_text),
            generate_structured=AsyncMock(side_effect=generate_structured),
        )

    return build
