"""Validated visual scenes described as data, with no executable drawing language."""

from itertools import pairwise
from typing import Annotated, Literal

from pydantic import AfterValidator, Field, StringConstraints, model_validator

from classroom.domain.lesson import DomainModel, checked_text

Label = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
    AfterValidator(checked_text),
]
Narration = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=500),
    AfterValidator(checked_text),
]
Coordinate = Annotated[float, Field(ge=-10000, le=10000, allow_inf_nan=False)]
Point = tuple[Coordinate, Coordinate]
Points = Annotated[tuple[Point, ...], Field(min_length=2, max_length=32)]


class Text(DomainModel):
    kind: Literal["text"] = "text"
    text: Narration


class Equation(DomainModel):
    kind: Literal["equation"] = "equation"
    expression: Label
    explanation: Narration


class Graph(DomainModel):
    kind: Literal["graph"] = "graph"
    horizontal: Label
    vertical: Label
    points: Points

    @model_validator(mode="after")
    def require_ordered_coordinates(self):
        if any(left[0] >= right[0] for left, right in pairwise(self.points)):
            raise ValueError("Graph points must have increasing horizontal coordinates")
        return self


class Flowchart(DomainModel):
    kind: Literal["flowchart"] = "flowchart"
    steps: Annotated[tuple[Label, ...], Field(min_length=2, max_length=12)]


class TimelineEntry(DomainModel):
    when: Label
    event: Label


class Timeline(DomainModel):
    kind: Literal["timeline"] = "timeline"
    entries: Annotated[tuple[TimelineEntry, ...], Field(min_length=2, max_length=12)]


class Vector(DomainModel):
    label: Label
    start: Point
    end: Point


class PhysicsDiagram(DomainModel):
    kind: Literal["physics"] = "physics"
    vectors: Annotated[tuple[Vector, ...], Field(min_length=1, max_length=12)]


class CircuitComponent(DomainModel):
    label: Label
    symbol: Literal["battery", "resistor", "lamp", "switch-open", "switch-closed"]


class Circuit(DomainModel):
    kind: Literal["circuit"] = "circuit"
    components: Annotated[tuple[CircuitComponent, ...], Field(min_length=2, max_length=12)]


class Geometry(DomainModel):
    kind: Literal["geometry"] = "geometry"
    vertices: Annotated[tuple[Point, ...], Field(min_length=3, max_length=12)]


Block = Annotated[
    Text | Equation | Graph | Flowchart | Timeline | PhysicsDiagram | Circuit | Geometry,
    Field(discriminator="kind"),
]


class VisualStep(DomainModel):
    title: Label
    description: Narration
    blocks: Annotated[tuple[Block, ...], Field(min_length=1, max_length=4)]


class ReviewedVisual(DomainModel):
    topic_id: Label
    title: Label
    curriculum_version: Label
    steps: Annotated[tuple[VisualStep, ...], Field(min_length=1, max_length=8)]
