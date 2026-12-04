"""Deterministic lexical retrieval over authorized extracted pages."""

import re
from dataclasses import dataclass
from uuid import UUID, uuid5

from classroom.storage.study import StudyRepository

MAX_SOURCES = 5
MAX_RESULTS = 6
SEGMENT_CHARS = 800
EXTRACTION_VERSION = "text-v1"
WORD = re.compile(r"[^\W_]+", re.UNICODE)


@dataclass(frozen=True, slots=True)
class StudySource:
    id: UUID
    document_id: UUID
    document_name: str
    page: int
    offset: int
    text: str
    extraction_version: str


async def retrieve(
    repository: StudyRepository, owner: UUID, documents: tuple[UUID, ...], query: str
) -> tuple[StudySource, ...]:
    if len(documents) > MAX_SOURCES or len(query) > 500:
        raise ValueError("Study retrieval exceeds its configured bounds.")
    terms = set(WORD.findall(query.casefold()))
    if not terms or not documents:
        return ()
    matches: list[tuple[int, StudySource]] = []
    for identifier, name, pages in await repository.source_pages(owner, documents):
        for number, page in enumerate(pages, start=1):
            offset = 0
            while offset < len(page):
                end = min(offset + SEGMENT_CHARS, len(page))
                if end < len(page):
                    boundary = page.rfind(" ", offset + SEGMENT_CHARS // 2, end)
                    if boundary != -1:
                        end = boundary + 1
                passage = page[offset:end]
                score = len(terms.intersection(WORD.findall(passage.casefold())))
                if score:
                    matches.append(
                        (
                            score,
                            StudySource(
                                id=uuid5(identifier, f"{EXTRACTION_VERSION}:{number}:{offset}"),
                                document_id=identifier,
                                document_name=name,
                                page=number,
                                offset=offset,
                                text=passage,
                                extraction_version=EXTRACTION_VERSION,
                            ),
                        )
                    )
                offset = end
    matches.sort(key=lambda item: (-item[0], item[1].document_id, item[1].page, item[1].offset))
    return tuple(source for _, source in matches[:MAX_RESULTS])
