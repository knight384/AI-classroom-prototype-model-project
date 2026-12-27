"""Isolated repository with actual classroom lexical retrieval."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import async_sessionmaker

from classroom.storage.database import create_business_engine
from classroom.storage.models import Learner
from classroom.storage.study import StudyDocument, StudyRepository
from classroom.study_retrieval import retrieve
from classroom.tutor_contracts import TutorQuestion

from ..contracts import Hit, Passage, Query, Response
from .dataset import Document, digest


@asynccontextmanager
async def store(docs: tuple[Document, ...]) -> AsyncIterator[StudyRepository]:
    engine = create_business_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.begin() as conn:
            for table in (Learner.__table__, StudyDocument.__table__):
                await conn.run_sync(table.create)
        sessions = async_sessionmaker(engine, expire_on_commit=False)
        stamp = datetime(2026, 1, 1, tzinfo=UTC)
        async with sessions.begin() as session:
            for owner in sorted({d.source.owner for d in docs}):
                session.add(Learner(id=UUID(owner), created_at=stamp))
            await session.flush()
            for d in docs:
                s = d.source
                if s.state == "withdrawn":
                    continue
                if s.state != "ready" or s.revision != digest(d.pages):
                    raise ValueError("Unexpected source snapshot")
                session.add(
                    StudyDocument(
                        id=UUID(s.document),
                        owner_id=UUID(s.owner),
                        name=f"{d.family}-{d.role}.pdf",
                        media_type="application/pdf",
                        digest=s.revision,
                        size_bytes=sum(len(p.encode()) for p in d.pages),
                        page_count=len(d.pages),
                        pages=list(d.pages),
                        created_at=stamp,
                        status="ready",
                    )
                )
        yield StudyRepository(sessions)
    finally:
        await engine.dispose()


async def lexical(repository: StudyRepository, query: Query) -> Response:
    owner = UUID(query.owner)
    request = TutorQuestion(question=query.question, documents=tuple(map(UUID, query.documents)))
    ids = request.documents
    available = await repository.source_pages(owner, ids) if ids else ()
    # Same full-selection condition as TutorService, before retrieval.
    if len(available) != len(ids):
        return Response(denied=True)
    pages = {key: values for key, _, values in available}
    matches = await retrieve(repository, owner, ids, request.question)
    hits = []
    for rank, m in enumerate(matches):
        source = pages[m.document_id]
        if (
            m.extraction_version != "text-v1"
            or m.page < 1
            or source[m.page - 1][m.offset : m.offset + len(m.text)] != m.text
        ):
            raise ValueError("Retrieval snapshot mismatch")
        anchor = Passage(
            document=m.document_id.hex,
            revision=digest(source),
            chunk=m.id.hex,
            page=m.page,
            offset=m.offset,
            length=len(m.text),
        )
        # retrieve exposes final order, not raw scores. Preserve every rank.
        hits.append(Hit(passage=anchor, score=-rank))
    return Response(hits=tuple(hits))
