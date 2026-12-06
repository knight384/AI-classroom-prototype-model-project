"""Convert a validated visual into a bounded video storyboard and captions."""

from html import escape
from typing import Annotated

from pydantic import Field

from classroom.domain.lesson import DomainModel
from classroom.visual_contracts import Label, Narration, ReviewedVisual, VisualStep
from classroom.visual_generation import GeneratedVisual


class Shot(DomainModel):
    start_ms: Annotated[int, Field(ge=0, le=96000)]
    end_ms: Annotated[int, Field(gt=0, le=96000)]
    step: VisualStep


class VisualStoryboard(DomainModel):
    title: Label
    shots: Annotated[tuple[Shot, ...], Field(min_length=1, max_length=8)]
    duration_ms: Annotated[int, Field(gt=0, le=96000)]
    transcript: tuple[Narration, ...]
    captions_vtt: str


def timestamp(ms: int) -> str:
    seconds, remainder = divmod(ms, 1000)
    minutes, seconds = divmod(seconds, 60)
    return f"00:{minutes:02d}:{seconds:02d}.{remainder:03d}"


def storyboard(scene: ReviewedVisual | GeneratedVisual) -> VisualStoryboard:
    shots = []
    cues = ["WEBVTT", ""]
    offset = 0
    for step in scene.steps:
        duration = min(12000, max(4000, len(step.description.split()) * 430))
        shot = Shot(start_ms=offset, end_ms=offset + duration, step=step)
        shots.append(shot)
        # Collapse line breaks and escape markup so source text cannot create cues.
        caption = escape(" ".join(step.description.split()), quote=False)
        cues.extend([f"{timestamp(shot.start_ms)} --> {timestamp(shot.end_ms)}", caption, ""])
        offset = shot.end_ms
    return VisualStoryboard(
        title=scene.title,
        shots=tuple(shots),
        duration_ms=offset,
        transcript=tuple(step.description for step in scene.steps),
        captions_vtt="\n".join(cues) + "\n",
    )
