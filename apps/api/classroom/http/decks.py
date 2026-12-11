from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, Request, Response

from classroom.http.classroom import Key, Owner
from classroom.storage.card_generation import (
    CardGenerationRepository,
    CardGenerationRequest,
    CardGenerationView,
)
from classroom.storage.card_reviews import (
    ReviewCommand,
    ReviewRepository,
    ReviewView,
    ScheduledCard,
)
from classroom.storage.cards import CardChange, CardContent, CardRepository, CardRevision, CardView
from classroom.storage.decks import DeckName, DeckRepository, DeckView
from classroom.storage.revision import RevisionRepository, RevisionSnapshot

router = APIRouter(prefix="/v1/study/decks")


def repository(request: Request) -> DeckRepository:
    return DeckRepository(request.app.state.classroom_sessions)


@router.get("/revision")
async def revision_snapshot(
    request: Request,
    owner: Owner,
    timezone: Annotated[str, Query(min_length=1, max_length=80)] = "UTC",
) -> RevisionSnapshot:
    revisions = RevisionRepository(request.app.state.classroom_sessions)
    return await revisions.summary(owner.learner_id, timezone)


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


def card_repository(request: Request) -> CardRepository:
    return CardRepository(request.app.state.classroom_sessions)


@router.get("/{identifier}/cards")
async def list_cards(identifier: UUID, request: Request, owner: Owner) -> tuple[CardView, ...]:
    return await card_repository(request).list(owner.learner_id, identifier)


@router.post("/{identifier}/cards", status_code=201)
async def create_card(
    identifier: UUID, body: CardContent, request: Request, owner: Owner, key: Key
) -> CardView:
    return await card_repository(request).create(owner.learner_id, identifier, key, body)


@router.post("/{identifier}/cards/{card}/edit")
async def edit_card(
    identifier: UUID, card: UUID, body: CardChange, request: Request, owner: Owner
) -> CardView:
    return await card_repository(request).edit(owner.learner_id, identifier, card, body)


@router.post("/{identifier}/cards/{card}/remove", status_code=204)
async def remove_card(
    identifier: UUID, card: UUID, body: CardRevision, request: Request, owner: Owner
) -> Response:
    await card_repository(request).delete(owner.learner_id, identifier, card, body.revision)
    return Response(status_code=204)


def generations(request: Request) -> CardGenerationRepository:
    return CardGenerationRepository(request.app.state.classroom_sessions)


@router.post("/{identifier}/card-jobs", status_code=202)
async def generate_deck_cards(
    identifier: UUID, body: CardGenerationRequest, request: Request, owner: Owner, key: Key
) -> CardGenerationView:
    return await generations(request).accept(
        owner.learner_id,
        identifier,
        key,
        body,
        request.app.state.study_settings.worker_max_attempts,
    )


@router.get("/{identifier}/card-jobs")
async def list_card_jobs(
    identifier: UUID, request: Request, owner: Owner
) -> tuple[CardGenerationView, ...]:
    return await generations(request).list(owner.learner_id, identifier)


@router.post("/{identifier}/card-jobs/{job}/drafts/{index}/accept")
async def accept_card_draft(
    identifier: UUID, job: UUID, index: int, body: CardContent, request: Request, owner: Owner
) -> CardView:
    card = await generations(request).decide(owner.learner_id, identifier, job, index, body)
    assert card is not None
    return card


@router.post("/{identifier}/card-jobs/{job}/drafts/{index}/reject", status_code=204)
async def reject_card_draft(
    identifier: UUID, job: UUID, index: int, request: Request, owner: Owner
) -> Response:
    await generations(request).decide(owner.learner_id, identifier, job, index, None)
    return Response(status_code=204)


@router.get("/{identifier}/review-queue")
async def card_review_queue(
    identifier: UUID,
    request: Request,
    owner: Owner,
    timezone: Annotated[str, Query(min_length=1, max_length=80)] = "UTC",
) -> tuple[ScheduledCard, ...]:
    reviews = ReviewRepository(request.app.state.classroom_sessions)
    return await reviews.queue(owner.learner_id, identifier, timezone)


@router.post("/{identifier}/cards/{card}/review", status_code=201)
async def review_deck_card(
    identifier: UUID, card: UUID, body: ReviewCommand, request: Request, owner: Owner, key: Key
) -> ReviewView:
    reviews = ReviewRepository(request.app.state.classroom_sessions)
    return await reviews.review(owner.learner_id, identifier, card, key, body)
