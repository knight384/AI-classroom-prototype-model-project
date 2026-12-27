"""Positive-IDF BM25 over authorized, single-window E2 pages only."""

from collections import Counter
from collections.abc import Sequence
from math import fsum, log1p
from uuid import UUID, uuid5

from pydantic import Field, FiniteFloat

from classroom.storage.study import StudyRepository
from classroom.study_retrieval import EXTRACTION_VERSION, MAX_RESULTS, SEGMENT_CHARS, WORD
from classroom.tutor_contracts import TutorQuestion

from ..benchmark.dataset import digest
from ..contracts import Hit, Passage, Query, Record, Response


class Parameters(Record):
    k1: FiniteFloat = Field(gt=0, le=10)
    b: FiniteFloat = Field(ge=0, le=1)


def scores(question: str, pages: Sequence[str], params: Parameters) -> list[float]:
    """Align one score per page, including zeros. Terms count once per query."""
    terms = sorted(set(WORD.findall(question.casefold())))
    counts = [Counter(WORD.findall(text.casefold())) for text in pages]
    n = len(counts)
    lengths = [row.total() for row in counts]
    if not any(lengths) or not terms:
        return [0.0] * n
    avg = sum(lengths) / n
    weights = {}
    for term in terms:
        df = sum(term in row for row in counts)
        weights[term] = log1p((n - df + 0.5) / (df + 0.5))
    values = []
    for row, length in zip(counts, lengths, strict=True):
        norm = params.k1 * (1 - params.b + params.b * length / avg)
        values.append(
            fsum(weights[t] * row[t] * (params.k1 + 1) / (row[t] + norm) for t in terms if row[t])
        )
    return values


async def candidate(repo: StudyRepository, q: Query, *, params: Parameters) -> Response:
    owner = UUID(q.owner)
    request = TutorQuestion(question=q.question, documents=tuple(map(UUID, q.documents)))
    ids = request.documents
    if not ids:
        return Response()
    selected = await repo.source_pages(owner, ids)
    if {key for key, _, _ in selected} != set(ids):
        return Response(denied=True)
    # Match the second read in retrieve. Fail closed if the snapshot changed.
    current = await repo.source_pages(owner, ids)
    initial = {key: pages for key, _, pages in selected}
    if {key: pages for key, _, pages in current} != initial:
        return Response(denied=True)
    windows = [
        (key, page, text) for key, _, pages in current for page, text in enumerate(pages, 1) if text
    ]
    if any(len(text) > SEGMENT_CHARS for _, _, text in windows):
        raise ValueError("E3 requires single-window pages")
    values = scores(request.question, [text for _, _, text in windows], params)
    ranked = sorted(
        (
            (score, key, page, text)
            for score, (key, page, text) in zip(values, windows, strict=True)
            if score > 0
        ),
        key=lambda item: (-item[0], item[1], item[2]),
    )
    hits = []
    for rank, (_, key, page, text) in enumerate(ranked[:MAX_RESULTS]):
        passage = Passage(
            document=key.hex,
            revision=digest(initial[key]),
            chunk=uuid5(key, f"{EXTRACTION_VERSION}:{page}:0").hex,
            page=page,
            offset=0,
            length=len(text),
        )
        hits.append(Hit(passage=passage, score=-rank))
    return Response(hits=tuple(hits))
