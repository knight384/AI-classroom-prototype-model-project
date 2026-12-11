"""Original multiple-choice items reserved for server-scored mock exams."""

from dataclasses import dataclass
from random import SystemRandom
from typing import Literal
from uuid import UUID, uuid4

from classroom.domain.lesson import DomainModel

Difficulty = Literal["foundation", "applied", "mixed"]


class ExamOption(DomainModel):
    id: UUID
    text: str


class ExamQuestion(DomainModel):
    id: UUID
    topic: str
    prompt: str
    options: tuple[ExamOption, ...]


class ExamItem(ExamQuestion):
    correct: UUID
    explanation: str


@dataclass(frozen=True)
class QuestionSeed:
    topic: str
    difficulty: Difficulty
    prompt: str
    correct: str
    distractors: tuple[str, str, str]
    explanation: str


_ITEMS = (
    QuestionSeed(
        "electric-circuits",
        "foundation",
        "A switch opens the only conducting loop in a simple battery circuit. What happens?",
        "Current stops through the loop.",
        ("Current doubles.", "The battery changes polarity.", "The wires retain a steady current."),
        "An open switch breaks the conducting path, so the loop has no steady current.",
    ),
    QuestionSeed(
        "electric-circuits",
        "foundation",
        "Which measurement is the rate at which charge passes through a point in a wire?",
        "Electric current",
        ("Potential difference", "Electrical resistance", "Transferred energy"),
        "Electric current measures charge passing a point per unit time.",
    ),
    QuestionSeed(
        "electric-circuits",
        "applied",
        "Twelve coulombs cross a point in a wire in four seconds. What is the average current?",
        "3 A",
        ("4 A", "8 A", "48 A"),
        "Current is charge divided by time. 12 C divided by 4 s is 3 A.",
    ),
    QuestionSeed(
        "electric-circuits",
        "applied",
        "One of two parallel branches is opened. What happens to the other branch?",
        "It still has a closed conducting path.",
        (
            "It necessarily opens too.",
            "Its resistance becomes zero.",
            "Its battery must reverse polarity.",
        ),
        "Each parallel branch has its own path across the supply.",
    ),
    QuestionSeed(
        "ohms-law",
        "foundation",
        "Which unit measures electrical resistance?",
        "Ohm",
        ("Volt", "Ampere", "Watt"),
        "Resistance is measured in ohms. Potential difference, current and power use other units.",
    ),
    QuestionSeed(
        "ohms-law",
        "foundation",
        "For an ideal resistor at constant temperature, which quantities are proportional?",
        "Potential difference and current",
        ("Power and energy", "Time and resistance", "Charge and resistance"),
        "For fixed resistance, the relation V = IR makes voltage proportional to current.",
    ),
    QuestionSeed(
        "ohms-law",
        "applied",
        "A 7 Ω resistor carries 2 A. What is the potential difference across it?",
        "14 V",
        ("3.5 V", "7 V", "9 V"),
        "Using V = IR gives 2 A × 7 Ω = 14 V.",
    ),
    QuestionSeed(
        "ohms-law",
        "applied",
        "At 18 V, resistance rises from 3 Ω to 6 Ω. What happens to current?",
        "It falls from 6 A to 3 A.",
        ("It rises from 3 A to 6 A.", "It stays at 6 A.", "It falls from 18 A to 6 A."),
        "At fixed voltage, doubling resistance halves the current because I = V/R.",
    ),
    QuestionSeed(
        "electric-power",
        "foundation",
        "Which quantity is the rate of electrical energy transfer?",
        "Power",
        ("Charge", "Resistance", "Current"),
        "Power is energy transferred per unit time.",
    ),
    QuestionSeed(
        "electric-power",
        "foundation",
        "A device is rated at 1 W. What does that rating mean under its rated conditions?",
        "It transfers 1 joule of energy each second.",
        (
            "It moves 1 coulomb every second.",
            "It requires exactly 1 ampere.",
            "It stores 1 joule indefinitely.",
        ),
        "One watt equals one joule per second.",
    ),
    QuestionSeed(
        "electric-power",
        "applied",
        "A device draws 3 A from a 9 V supply. What is the electrical power supplied?",
        "27 W",
        ("3 W", "6 W", "12 W"),
        "Electrical power is P = VI, so 9 V × 3 A = 27 W.",
    ),
    QuestionSeed(
        "electric-power",
        "applied",
        "A constant 6 W lamp runs for 5 s. How much electrical energy is transferred?",
        "30 J",
        ("1.2 J", "6 J", "11 J"),
        "Energy is power multiplied by time. 6 W × 5 s = 30 J.",
    ),
)


def available_items(topics: tuple[str, ...], difficulty: Difficulty) -> int:
    return sum(
        item.topic in topics and (difficulty == "mixed" or item.difficulty == difficulty)
        for item in _ITEMS
    )


def make_items(topics: tuple[str, ...], difficulty: Difficulty, count: int) -> tuple[ExamItem, ...]:
    random = SystemRandom()
    groups = {
        topic: [
            item
            for item in _ITEMS
            if item.topic == topic and (difficulty == "mixed" or item.difficulty == difficulty)
        ]
        for topic in topics
    }
    for group in groups.values():
        random.shuffle(group)
    seeds = [group.pop() for group in groups.values()]
    remaining = [seed for group in groups.values() for seed in group]
    seeds.extend(random.sample(remaining, count - len(seeds)))
    random.shuffle(seeds)
    items = []
    for seed in seeds:
        answer = ExamOption(id=uuid4(), text=seed.correct)
        options = [answer, *(ExamOption(id=uuid4(), text=text) for text in seed.distractors)]
        random.shuffle(options)
        items.append(
            ExamItem(
                id=uuid4(),
                topic=seed.topic,
                prompt=seed.prompt,
                options=tuple(options),
                correct=answer.id,
                explanation=seed.explanation,
            )
        )
    return tuple(items)
