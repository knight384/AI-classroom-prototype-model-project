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


def test_private_saved_visual_lifecycle(business_db, signer):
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
                headers = {"Authorization": "Bearer " + sign(sub=str(uuid4()))}
                foreign = {"Authorization": "Bearer " + sign(sub=str(uuid4()))}
                reviewed = await client.get("/v1/study/visuals/ohms-law", headers=headers)
                assert reviewed.status_code == 200
                library = "/v1/study/saved-visuals"
                command = {**headers, "Idempotency-Key": "save-reviewed"}
                payload = {"topic_id": "ohms-law"}
                first, replay = await asyncio.gather(
                    client.post(library, json=payload, headers=command),
                    client.post(library, json=payload, headers=command),
                )
                assert first.status_code == replay.status_code == 201
                assert first.json() == replay.json()
                assert first.json()["scene"] == reviewed.json()
                saved_path = library + "/" + first.json()["id"]
                assert len((await client.get(library, headers=headers)).json()) == 1
                assert (await client.get(library, headers=foreign)).json() == []
                assert (await client.get(saved_path, headers=foreign)).status_code == 404
                assert (await client.delete(saved_path, headers=foreign)).status_code == 404
                assert (await client.get(saved_path, headers=headers)).json() == first.json()
                storyboard = await client.get(saved_path + "/storyboard", headers=headers)
                assert storyboard.status_code == 200
                plan = storyboard.json()
                assert plan["duration_ms"] == plan["shots"][-1]["end_ms"]
                assert plan["captions_vtt"].startswith("WEBVTT")
                assert (
                    await client.get(saved_path + "/storyboard", headers=foreign)
                ).status_code == 404

                assert (await client.delete(saved_path, headers=headers)).status_code == 204
                assert (await client.get(saved_path, headers=headers)).status_code == 404
                assert (
                    await client.get(saved_path + "/storyboard", headers=headers)
                ).status_code == 404
                assert (
                    await client.post(library, json=payload, headers=command)
                ).status_code == 404

    run_case(business_db, run)
