"""Small synthetic scoring probes. These rankings are scripted, never retrieved."""

from .contracts import Case, Hit, Judgment, Passage, Query, Response, Source

QUESTION = "Which quantity is measured in ohms?"
PASSAGES = {
    "unit": "Resistance is measured in ohms.",
    "formula": "For a resistor, R = V / I when I is nonzero.",
    "power": "Power is measured in watts.",
}


def anchor(
    document: str = "circuits", chunk: str = "unit", offset: int = 0, revision: str = "r1"
) -> Passage:
    return Passage(
        document=document,
        revision=revision,
        chunk=chunk,
        page=1,
        offset=offset,
        length=len(PASSAGES.get(chunk, "Unknown passage")),
    )


UNIT = anchor()
FORMULA = anchor(chunk="formula", offset=100)
OTHER = anchor(chunk="power", offset=200)
COPY = anchor("glossary")
SOURCES = (
    Source(document="circuits", revision="r1", owner="ada"),
    Source(document="glossary", revision="r1", owner="ada"),
    Source(document="foreign", revision="r1", owner="ben"),
    Source(document="removed", revision="r1", owner="ada", state="withdrawn"),
)
GOLD = (
    Judgment(passage=UNIT, grade=3, group="unit"),
    Judgment(passage=FORMULA, grade=1, group="formula"),
    Judgment(passage=OTHER, grade=0, group="power"),
    Judgment(passage=COPY, grade=0, group="copy"),
)


def example(name: str) -> Case:
    return Case(
        query=Query(
            case_id=name,
            owner="ada",
            documents=("circuits", "glossary"),
            question=QUESTION + " Use the circuits source.",
        ),
        sources=SOURCES,
        judgments=GOLD,
    )


def ranking(*passages: Passage) -> Response:
    return Response(hits=tuple(Hit(passage=p, score=-i) for i, p in enumerate(passages)))


def probes() -> tuple[tuple[Case, ...], dict[str, Response]]:
    rows = {
        "ideal": ranking(UNIT, FORMULA),
        "late": ranking(OTHER, FORMULA, UNIT),
        "duplicate": ranking(UNIT, UNIT, FORMULA),
        "empty": ranking(),
        "wrong-source": ranking(COPY),
        "stale": ranking(anchor(revision="r0")),
        "foreign": ranking(anchor("foreign")),
        "withdrawn": ranking(anchor("removed")),
        "unknown": ranking(anchor("missing")),
    }
    return tuple(map(example, rows)), rows
