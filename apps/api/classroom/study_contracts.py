from datetime import datetime
from typing import Literal
from uuid import UUID

from classroom.domain.lesson import DomainModel


class StudyDocumentView(DomainModel):
    id: UUID
    name: str
    media_type: Literal[
        "text/plain",
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ]
    size_bytes: int
    page_count: int
    created_at: datetime
    status: Literal["queued", "processing", "ready", "failed"]


class StudyPage(DomainModel):
    number: int
    text: str
