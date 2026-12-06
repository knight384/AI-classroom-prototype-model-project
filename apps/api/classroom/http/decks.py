from uuid import UUID

from fastapi import APIRouter, Request, Response

from classroom.http.classroom import Key, Owner
from classroom.storage.decks import DeckName, DeckRepository, DeckView

router = APIRouter(prefix="/v1/study/decks")


def repository(request: Request) -> DeckRepository:
    return DeckRepository(request.app.state.classroom_sessions)


@router.post("", status_code=201)
async def create_deck(body: DeckName, request: Request, owner: Owner, key: Key) -> DeckView:
    return await repository(request).create(owner.learner_id, key, body)


@router.get("")
async def list_decks(request: Request, owner: Owner) -> tuple[DeckView, ...]:
    return await repository(request).list(owner.learner_id)


@router.post("/{identifier}/title")
async def rename_deck(identifier: UUID, body: DeckName, request: Request, owner: Owner) -> DeckView:
    return await repository(request).rename(owner.learner_id, identifier, body)


@router.delete("/{identifier}", status_code=204)
async def delete_deck(identifier: UUID, request: Request, owner: Owner) -> Response:
    await repository(request).delete(owner.learner_id, identifier)
    return Response(status_code=204)
