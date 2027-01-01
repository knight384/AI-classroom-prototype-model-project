"""Portable presentation choices. Do not persist device names or playback state."""

from hashlib import sha256
from typing import Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from classroom.characters import collections
from classroom.storage.contracts import StorageCode, StorageError
from classroom.storage.models import PresentationPreference
from classroom.storage.repository import Repository


class Closed(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class GuideChoice(Closed):
    collection: collections.Key
    character: collections.Key

    def available(self) -> bool:
        try:
            collections.select(self.collection, self.character)
        except ValueError:
            return False
        return any(
            pack.id == self.collection and pack.origin == "original" for pack in collections.BUNDLED
        )


class PresentationSettings(Closed):
    version: int = Field(ge=1, le=1)
    guide: GuideChoice | None
    text_only: bool
    narration: bool
    language: Literal["en"]
    speed: Literal[0.75, 1.0, 1.25, 1.5]

    @field_validator("speed", mode="before")
    @classmethod
    def require_numeric_speed(cls, value: object) -> object:
        if isinstance(value, bool):
            raise ValueError("Expected a playback rate")
        return value

    volume: int = Field(ge=0, le=10)
    voice: str | None = Field(pattern="^[a-f0-9]{64}$")


DEFAULTS = PresentationSettings(
    version=1,
    guide=None,
    text_only=False,
    narration=True,
    language="en",
    speed=1.0,
    volume=10,
    voice=None,
)


class PreferenceUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    revision: UUID | None
    settings: PresentationSettings


class PreferenceView(BaseModel):
    revision: UUID | None
    settings: PresentationSettings
    unavailable: bool = False


def view(row: PresentationPreference | None) -> PreferenceView:
    if row is None:
        return PreferenceView(revision=None, settings=DEFAULTS)
    try:
        settings = PresentationSettings.model_validate(row.settings)
    except ValidationError:
        return PreferenceView(revision=row.revision, settings=DEFAULTS, unavailable=True)
    unavailable = settings.guide is not None and not settings.guide.available()
    if unavailable:
        settings = settings.model_copy(update={"guide": None})
    return PreferenceView(revision=row.revision, settings=settings, unavailable=unavailable)


class PreferenceRepository(Repository):
    async def get(self, owner: UUID) -> PreferenceView:
        async with self._read() as session:
            return view(await session.get(PresentationPreference, owner))

    async def save(self, owner: UUID, command: PreferenceUpdate, key: str) -> PreferenceView:
        fingerprint = sha256((key + "|" + command.model_dump_json()).encode()).hexdigest()
        async with self._owned_write(owner) as (session, learner):
            if learner.account_status != "active":
                raise StorageError(StorageCode.CONFLICT)
            guide = command.settings.guide
            if guide and not guide.available():
                raise StorageError(StorageCode.CONFLICT)
            row = await session.get(PresentationPreference, owner)
            if row and row.receipt == fingerprint:
                return view(row)
            if command.revision != (row.revision if row else None):
                raise StorageError(StorageCode.CONFLICT)
            if row is None:
                row = PresentationPreference(owner_id=owner)
                session.add(row)
            row.settings = command.settings.model_dump(mode="json")
            row.revision = uuid4()
            row.receipt = fingerprint
            await session.flush()
            return view(row)
