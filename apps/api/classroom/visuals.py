"""Reviewed curriculum visual explanations using deterministic scene data."""

from classroom.adaptive.catalog import MVP_CURRICULUM
from classroom.storage.contracts import StorageCode, StorageError
from classroom.visual_contracts import (
    Circuit,
    CircuitComponent,
    Equation,
    Flowchart,
    Graph,
    ReviewedVisual,
    Text,
    VisualStep,
)

CIRCUIT = Circuit(
    components=(
        CircuitComponent(label="Battery", symbol="battery"),
        CircuitComponent(label="Closed switch", symbol="switch-closed"),
        CircuitComponent(label="Resistor", symbol="resistor"),
    )
)

SCENES = {
    "electric-circuits": (
        VisualStep(
            title="Follow a closed circuit",
            description="A battery, a closed switch and a resistor form one continuous loop.",
            blocks=(CIRCUIT,),
        ),
        VisualStep(
            title="Predict what happens when the switch opens",
            description="Opening the switch breaks the conducting path, so current stops.",
            blocks=(Flowchart(steps=("Open the switch", "Break the path", "Current stops")),),
        ),
    ),
    "ohms-law": (
        VisualStep(
            title="Relate voltage, current and resistance",
            description="At constant temperature, an ohmic resistor follows V = IR.",
            blocks=(
                CIRCUIT,
                Equation(
                    expression="V = I × R",
                    explanation="At fixed resistance, doubling current doubles voltage.",
                ),
            ),
        ),
        VisualStep(
            title="Read the slope",
            description="For a 2 ohm resistor, the voltage increases by 2 volts per ampere.",
            blocks=(
                Graph(
                    horizontal="Current (A)",
                    vertical="Voltage (V)",
                    points=((0, 0), (1, 2), (2, 4), (3, 6)),
                ),
            ),
        ),
    ),
    "electric-power": (
        VisualStep(
            title="Calculate electrical power",
            description="Multiply voltage by current to find energy transferred per second.",
            blocks=(
                Equation(expression="P = V × I", explanation="A 6 V device drawing 2 A uses 12 W."),
            ),
        ),
        VisualStep(
            title="Connect power and energy",
            description="For constant power, multiply power by elapsed time.",
            blocks=(Text(text="A 12 W device transfers 12 joules each second."),),
        ),
    ),
}


def reviewed_visual(topic_id: str) -> ReviewedVisual:
    steps = SCENES.get(topic_id)
    if steps is None:
        raise StorageError(StorageCode.NOT_FOUND)
    topic, _, _ = MVP_CURRICULUM.topic(topic_id)
    return ReviewedVisual(
        topic_id=topic_id,
        title=topic.title,
        curriculum_version=MVP_CURRICULUM.version,
        steps=steps,
    )
