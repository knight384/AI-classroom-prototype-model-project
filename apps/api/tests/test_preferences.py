import asyncio
from hashlib import sha256
from uuid import uuid4

import httpx
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect
from test_auth import ORIGIN
from test_auth import signer as signer
from test_migration import INI
from test_persistence import business_db as business_db
from test_persistence import run_case

from classroom.auth import SupabaseVerifier
from classroom.characters import collections
from classroom.config import Settings
from classroom.http.main import create_app
from classroom.storage.preferences import DEFAULTS


def test_preferences(business_db, signer, monkeypatch):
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
                url = "/v1/me/preferences"

                def headers():
                    uid = str(uuid4())
                    return {
                        "Authorization": "Bearer " + sign(sub=uid),
                        "X-Preference-Scope": sha256(uid.encode()).hexdigest(),
                        "Idempotency-Key": str(uuid4()),
                    }

                owner, other = headers(), headers()
                assert (await client.get(url)).status_code == 401
                first = await client.get(url, headers=owner)
                assert first.status_code == 200 and first.json()["revision"] is None
                assert "no-store" in first.headers["cache-control"]
                settings = DEFAULTS.model_dump()
                payload = {"settings": settings, "revision": None}

                async def send(body, extra=None):
                    return await client.post(url, json=body, headers=extra or owner)

                assert (await send({**payload, "owner": "someone"})).status_code == 422
                assert (
                    await send(
                        payload, {**other, "X-Preference-Scope": owner["X-Preference-Scope"]}
                    )
                ).status_code == 403
                for change in (
                    {"voice": "name"},
                    {"speed": 2},
                    {"speed": True},
                    {"volume": 11},
                    {"version": 2},
                    {"narration": "true"},
                    {"text_only": 1},
                    {"guide": {"collection": "../", "character": "tavi-reed"}},
                ):
                    assert (
                        await send({**payload, "settings": {**settings, **change}})
                    ).status_code == 422
                assert (await send({**payload, "junk": "x" * 20000})).status_code == 413
                for group, name in [("external", "tavi-reed"), ("original", "absent")]:
                    settings["guide"] = {"collection": group, "character": name}
                    assert (await send(payload)).status_code == 409
                for guide in collections.BUNDLED[0].guides:
                    settings["guide"] = {"collection": "original", "character": guide.id}
                    owner["Idempotency-Key"] = str(uuid4())
                    one, two = await asyncio.gather(send(payload), send(payload))
                    assert one.status_code == 200 and one.json() == two.json()
                    assert (await client.get(url, headers=owner)).json()["settings"] == settings
                    payload["revision"] = one.json()["revision"]
                assert (await client.get(url, headers=other)).json() == first.json()
                updates = await asyncio.gather(
                    *(
                        send(
                            {**payload, "settings": {**settings, "volume": n}},
                            {**owner, "Idempotency-Key": str(uuid4())},
                        )
                        for n in (3, 4)
                    )
                )
                assert sorted(r.status_code for r in updates) == [200, 409]
                saved = (await client.get(url, headers=owner)).json()
                pack = collections.BUNDLED[0]
                from datetime import UTC, datetime

                for change in (
                    {"available": False},
                    {"guides": ()},
                    {
                        "grant": pack.grant.model_copy(
                            update={"expires": datetime(2000, 1, 1, tzinfo=UTC)}
                        )
                    },
                ):
                    monkeypatch.setattr(collections, "BUNDLED", (pack.model_copy(update=change),))
                    safe = (await client.get(url, headers=owner)).json()
                    assert safe["unavailable"] and safe["settings"]["guide"] is None
                    assert safe["revision"] == saved["revision"]
                    assert (
                        await send({**payload, "revision": saved["revision"]})
                    ).status_code == 409
                reset = await send(
                    {"revision": saved["revision"], "settings": DEFAULTS.model_dump()}
                )
                assert (
                    reset.status_code == 200
                    and reset.json()["settings"] == first.json()["settings"]
                )

    run_case(business_db, run)


def test_preference_rollback(business_db):
    _, url = business_db
    engine = create_engine(
        url.set(drivername="sqlite") if url.drivername.startswith("sqlite") else url
    )
    config = Config(str(INI))
    try:
        command.downgrade(config, "0023_mock_exam_attempts")
        assert "presentation_preferences" not in inspect(engine).get_table_names()
        assert "learners" in inspect(engine).get_table_names()
        command.upgrade(config, "head")
        assert "presentation_preferences" in inspect(engine).get_table_names()
    finally:
        engine.dispose()
