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
