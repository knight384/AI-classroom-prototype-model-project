"""Trusted style resolution. Learner text never enters the instruction channel."""

import json
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from classroom.characters.collections import select as guide_for
from classroom.characters.registry import resolve
from classroom.storage.models import Observation
from classroom.tutor_contracts import Mode, TeachingSnapshot, TutorGuide

MODES: dict[Mode, str] = {
    "direct": "Explain directly and give a concise conclusion.",
    "socratic": "Ask one guiding question. Wait for the learner before explaining.",
    "hint": "Give only the next small hint. Build on the learner's current attempt.",
    "predict": "Invite a prediction and its rationale before showing the outcome.",
    "simpler": "Use short sentences, define jargon and offer one concrete analogy.",
    "deeper": "Explain assumptions, derivation and limits at greater depth.",
    "example": "Label a worked example. Show givens, formula, substitution, units and check.",
    "check": "Ask one ungraded knowledge check without disclosing the solution.",
    "clarify": "Check the premise against evidence. Correct gently without diagnosing.",
}


def snapshot(guide: TutorGuide) -> TeachingSnapshot:
    method = guide_for(guide.collection, guide.id).method
    profile = resolve(method)
    return TeachingSnapshot(method=method, version=profile.identity.version, style=profile.style)


def validate(guide: TutorGuide, accepted: TeachingSnapshot) -> None:
    if guide_for(guide.collection, guide.id).method != accepted.method:
        raise ValueError("Guide method changed")


def instruction(guide: TutorGuide, scaffold: bool, accepted: TeachingSnapshot | None = None) -> str:
    accepted = accepted or snapshot(guide)
    validate(guide, accepted)
    style = accepted.style.model_dump()
    return (
        " Apply this teaching method only to presentation: "
        + json.dumps(style, sort_keys=True)
        + ". Adapt language to the question. Give concise worked steps when requested, "
        "or a single prompt for a hint. Check understanding without grading. "
        "Never claim personal history, mastery, human identity or emotional attachment."
        + (
            " Break the relevant concept into smaller steps and offer a targeted retry. "
            "Treat any misunderstanding as tentative."
            if scaffold
            else ""
        )
    )


async def needs_scaffold(session: AsyncSession, owner: UUID, epoch: int, question: str) -> bool:
    # Only a pacing signal leaves storage. Never transfer answer keys or observation text.
    concepts = await session.scalars(
        select(Observation.concept_id)
        .where(
            Observation.owner_id == owner,
            Observation.memory_epoch == epoch,
            Observation.status == "unresolved",
        )
        .order_by(Observation.created_at.desc(), Observation.id.desc())
        .limit(20)
    )
    import re

    words = set(re.findall(r"[a-z0-9]+", question.lower()))
    return any(set(concept.split("-")) <= words for concept in concepts)
