from typing import Literal

from pydantic import Field

from classroom.domain.lesson import (
    Concept,
    ConceptIdentifier,
    DomainModel,
    LearningTopic,
    ShortText,
)


class ReviewedTopic(DomainModel):
    id: ConceptIdentifier
    title: ShortText
    focus: tuple[ConceptIdentifier, ...] = Field(min_length=1, max_length=8)


class ConceptLink(DomainModel):
    source: ConceptIdentifier
    target: ConceptIdentifier
    relation: Literal["prerequisite", "related"]


class Curriculum(DomainModel):
    version: str = Field(min_length=1, max_length=32)
    concepts: tuple[Concept, ...]
    topics: tuple[ReviewedTopic, ...]
    links: tuple[ConceptLink, ...]

    def model_post_init(self, __context) -> None:
        ids = {concept.id for concept in self.concepts}
        topic_ids = {topic.id for topic in self.topics}
        if len(ids) != len(self.concepts) or len(topic_ids) != len(self.topics):
            raise ValueError("Curriculum identifiers must be unique")
        for entry in self.topics:
            if set(entry.focus) - ids or len(set(entry.focus)) != len(entry.focus):
                raise ValueError("Topic focus must reference unique reviewed concepts")
        for link in self.links:
            if {link.source, link.target} - ids or link.source == link.target:
                raise ValueError("Concept links must connect different reviewed concepts")

    def topic(self, topic_id: str) -> tuple[LearningTopic, tuple[str, ...], tuple[str, ...]]:
        entry = next(item for item in self.topics if item.id == topic_id)
        known = {concept.id: concept for concept in self.concepts}
        focus = set(entry.focus)
        related = set()
        for link in self.links:
            if link.source in focus:
                related.add(link.target)
            if link.relation == "related" and link.target in focus:
                related.add(link.source)
        related_ids = tuple(sorted(related - focus))
        topic = LearningTopic(
            id=entry.id,
            title=entry.title,
            concepts=tuple(known[key] for key in (*entry.focus, *related_ids)),
        )
        return topic, entry.focus, related_ids


MVP_CURRICULUM = Curriculum(
    version="cbse-physics-mvp-1",
    concepts=(
        Concept(id="current", label="Electric current"),
        Concept(id="voltage", label="Potential difference"),
        Concept(id="resistance", label="Electrical resistance"),
        Concept(id="ohms-law", label="Ohm's law"),
        Concept(id="electric-power", label="Electric power"),
        Concept(id="light-reflection", label="Reflection of light"),
    ),
    topics=(
        ReviewedTopic(
            id="electric-circuits", title="Electric circuits", focus=("current", "voltage")
        ),
        ReviewedTopic(
            id="ohms-law", title="Ohm's law", focus=("ohms-law", "current", "voltage", "resistance")
        ),
        ReviewedTopic(id="electric-power", title="Electric power", focus=("electric-power",)),
        ReviewedTopic(
            id="light-reflection", title="Reflection of light", focus=("light-reflection",)
        ),
    ),
    links=(
        ConceptLink(source="ohms-law", target="current", relation="prerequisite"),
        ConceptLink(source="ohms-law", target="voltage", relation="prerequisite"),
        ConceptLink(source="ohms-law", target="resistance", relation="prerequisite"),
        ConceptLink(source="electric-power", target="current", relation="prerequisite"),
        ConceptLink(source="electric-power", target="voltage", relation="prerequisite"),
        ConceptLink(source="electric-power", target="resistance", relation="related"),
        ConceptLink(source="electric-power", target="ohms-law", relation="related"),
    ),
)
