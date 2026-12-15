"""Circuit reference checks v1. Synthetic examples, never a live model score."""

import asyncio
import re
from fractions import Fraction

import pytest

from classroom.agents.teacher import TeacherAgent
from classroom.domain.lesson import StudentLearningContext
from classroom.domain.mock_exam import make_items

# Independent expectations keyed by question fragment, never by shuffled position.
ORACLE = {
    "A switch opens": ("Current stops through the loop.", "breaks the conducting path"),
    "Which measurement": ("Electric current", "charge passing a point per unit time"),
    "Twelve coulombs": (f"{12 // 4} A", "charge divided by time"),
    "One of two": ("It still has a closed conducting path.", "own path"),
    "Which unit": ("Ohm", "measured in ohms"),
    "For an ideal": ("Potential difference and current", "V = IR"),
    "A 7": (f"{7 * 2} V", "V = IR"),
    "At 18": (f"It falls from {18 // 3} A to {18 // 6} A.", "I = V/R"),
    "Which quantity": ("Power", "energy transferred per unit time"),
    "A device is rated": ("It transfers 1 joule of energy each second.", "joule per second"),
    "A device draws": (f"{9 * 3} W", "P = VI"),
    "A constant": (f"{6 * 5} J", "power multiplied by time"),
}


@pytest.mark.parametrize("topic", ["electric-circuits", "ohms-law", "electric-power"])
def test_circuit_bank(topic):
    mixed = make_items((topic,), "mixed", 4)
    prompts = set()
    for level in ("foundation", "applied"):
        for question in make_items((topic,), level, 2):
            assert question.topic == topic
            prompts.add(question.prompt)
            [(answer, reason)] = [
                value for prefix, value in ORACLE.items() if question.prompt.startswith(prefix)
            ]
            assert reason in question.explanation
            assert len({item.text.strip().casefold() for item in question.options}) == 4
            assert [o.id for o in question.options if o.text == answer] == [question.correct]
    assert len(prompts) == 4
    assert {q.prompt for q in mixed} == prompts


@pytest.mark.parametrize(
    "claim,supported",
    [
        ("12 V across 4 ohms gives 3 A.", True),
        ("12 V across 4 ohms gives 48 A.", False),
        ("12 V across 4 ohms gives 3 W.", False),
        ("12 V across 4 ohms gives 3 A. All metals are ideal.", False),
    ],
)
def test_teacher_reference_scope(classroom_topic, fake_provider, claim, supported):
    # Exact grammar for this one reference, not a general hallucination detector.
    provider = fake_provider(claim)
    result = asyncio.run(
        TeacherAgent(provider).explain(StudentLearningContext(topic=classroom_topic))
    )
    match = re.fullmatch(r"12 V across 4 ohms gives (\d+) A\.", result.value.text)
    assert bool(match and int(match[1]) == Fraction(12, 4)) == supported
