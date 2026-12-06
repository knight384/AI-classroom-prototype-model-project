import asyncio
from uuid import uuid4

import httpx
from test_auth import ORIGIN
from test_auth import signer as signer
from test_persistence import business_db as business_db
from test_persistence import run_case

from classroom.auth import SupabaseVerifier
from classroom.config import Settings
from classroom.http.main import create_app


def test_private_deck_commands(business_db, signer):
    public, sign = signer

    async def run():
        settings = Settings(
            supabase_url=ORIGIN,
            database_url=business_db[1].render_as_string(hide_password=False),
        )
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(lambda _: httpx.Response(200, json={"keys": [public]}))
        ) as jwks:
            app = create_app(settings, verifier=SupabaseVerifier(settings, jwks))
            async with (
                app.router.lifespan_context(app),
                httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=app), base_url="http://test"
                ) as client,
            ):
                owner = {"Authorization": "Bearer " + sign(sub=str(uuid4()))}
                other = {"Authorization": "Bearer " + sign(sub=str(uuid4()))}
                command = {**owner, "Idempotency-Key": "synthetic-deck"}
                collection = "/v1/study/decks"
                payload = {"title": "Ohm's law"}
                assert (await client.get(collection)).status_code == 401
                first, replay = await asyncio.gather(
                    client.post(collection, headers=command, json=payload),
                    client.post(collection, headers=command, json=payload),
                )
                assert first.status_code == replay.status_code == 201
                assert first.json() == replay.json()
                identifier = first.json()["id"]
                resource = f"{collection}/{identifier}"
                rename = {"title": "Circuits revision"}
                assert (await client.get(collection, headers=other)).json() == []
                denied = await client.post(resource + "/title", headers=other, json=rename)
                assert denied.status_code == 404
                assert (await client.delete(resource, headers=other)).status_code == 404
                renamed = await client.post(resource + "/title", headers=owner, json=rename)
                assert renamed.json()["title"] == rename["title"]
                assert (await client.get(collection, headers=owner)).json() == [renamed.json()]
                assert (
                    await client.post(collection, headers=command, json=rename)
                ).status_code == 409
                assert (await client.delete(resource, headers=owner)).status_code == 204
                assert (await client.get(collection, headers=owner)).json() == []
                assert (
                    await client.post(collection, headers=command, json=payload)
                ).status_code == 404

    run_case(business_db, run)


def test_manual_cards_are_private_versioned_and_deleted_with_the_deck(business_db):
    import pytest
    from pydantic import ValidationError

    from classroom.storage.cards import CardChange, CardContent, CardRepository, ManualCard
    from classroom.storage.catalog import CatalogRepository
    from classroom.storage.contracts import StorageCode, StorageError
    from classroom.storage.database import open_business_database
    from classroom.storage.decks import DeckName, DeckRepository

    with pytest.raises(ValidationError):
        CardContent(kind="cloze", prompt="No blank", answer="Voltage")

    async def run():
        owner, foreign = uuid4(), uuid4()
        async with open_business_database(business_db[1]) as sessions:
            for learner in (owner, foreign):
                await CatalogRepository(sessions).create_learner(learner)
            decks, cards = DeckRepository(sessions), CardRepository(sessions)
            deck = await decks.create(owner, "deck", DeckName(title="Electricity"))
            content = CardContent(
                kind="cloze", prompt="Voltage measures [...].", answer="difference"
            )
            first, replay = await asyncio.gather(
                cards.create(owner, deck.id, "first", content),
                cards.create(owner, deck.id, "first", content),
            )
            assert first == replay
            assert await cards.list(foreign, deck.id) == ()
            with pytest.raises(StorageError) as duplicate:
                await cards.create(owner, deck.id, "different-key", content)
            assert duplicate.value.code == StorageCode.CONFLICT
            formula = CardContent(kind="formula", prompt="Compute voltage", answer="V = I × R")
            update = CardChange(revision=1, content=formula)
            changes = await asyncio.gather(
                cards.edit(owner, deck.id, first.id, update),
                cards.edit(owner, deck.id, first.id, update),
                return_exceptions=True,
            )
            accepted = [item for item in changes if not isinstance(item, BaseException)]
            errors = [item for item in changes if isinstance(item, StorageError)]
            assert len(accepted) == len(errors) == 1
            assert accepted[0].revision == 2 and accepted[0].id == first.id
            assert errors[0].code == StorageCode.CONFLICT
            with pytest.raises(StorageError) as stale:
                await cards.delete(owner, deck.id, first.id, 1)
            assert stale.value.code == StorageCode.CONFLICT
            with pytest.raises(StorageError) as unauthorized:
                await cards.delete(foreign, deck.id, first.id, 2)
            assert unauthorized.value.code == StorageCode.NOT_FOUND
            await cards.delete(owner, deck.id, first.id, 2)
            with pytest.raises(StorageError) as deleted:
                await cards.create(owner, deck.id, "first", content)
            assert deleted.value.code == StorageCode.NOT_FOUND
            remaining = await cards.create(owner, deck.id, "remaining", formula)
            await decks.delete(owner, deck.id)
            assert await cards.list(owner, deck.id) == ()
            with pytest.raises(StorageError):
                await cards.create(owner, deck.id, "remaining", formula)
            async with sessions() as session:
                stored = await session.get(ManualCard, remaining.id)
                assert stored is not None and stored.content is None and stored.fingerprint is None

    run_case(business_db, run)
