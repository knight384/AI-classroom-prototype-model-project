import asyncio
import json
from time import time
from uuid import uuid4

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from sqlalchemy import update
from test_persistence import business_db as business_db
from test_persistence import run_case

from classroom.auth import AuthenticationUnavailable, InvalidAuthentication, SupabaseVerifier
from classroom.config import Settings
from classroom.http.main import create_app
from classroom.storage.database import open_business_database
from classroom.storage.models import Learner

ORIGIN = "https://classroom-auth.example"
ISSUER = f"{ORIGIN}/auth/v1"


@pytest.fixture
def signer():
    private = ec.generate_private_key(ec.SECP256R1())
    key = json.loads(jwt.algorithms.ECAlgorithm.to_jwk(private.public_key()))
    key.update(kid="active", alg="ES256", use="sig")

    def sign(*, missing=None, signing_key=private, algorithm="ES256", kid="active", **claims):
        payload = dict(
            iss=ISSUER,
            aud="authenticated",
            role="authenticated",
            sub=str(uuid4()),
            exp=int(time()) + 120,
        )
        payload.update(claims)
        if missing:
            del payload[missing]
        return jwt.encode(payload, signing_key, algorithm=algorithm, headers={"kid": kid})

    return key, sign


@pytest.mark.parametrize(
    "case",
    [
        "expiration",
        "nbf",
        "issuer",
        "audience",
        "subject",
        "missing",
        "signature",
        "unknown",
        "unsigned",
        "symmetric",
        "anonymous",
        "role",
        "malformed_exp",
        "future_iat",
        "invalid_iat",
        "invalid_nbf",
        "missing_sub",
        "nil_sub",
        "recovery",
        "mixed_recovery",
        "bad_amr",
        "noncanonical_sub",
    ],
)
def test_rejected_tokens(signer, case):
    key, sign = signer
    options = {
        "expiration": {"exp": int(time()) - 1},
        "nbf": {"nbf": int(time()) + 60},
        "issuer": {"iss": "https://different.example/auth/v1"},
        "audience": {"aud": "different"},
        "subject": {"sub": "not-a-uuid"},
        "missing": {"missing": "exp"},
        "signature": {"signing_key": ec.generate_private_key(ec.SECP256R1())},
        "unknown": {"kid": "unknown"},
        "unsigned": {"algorithm": "none", "signing_key": None},
        "symmetric": {"algorithm": "HS256", "signing_key": "a" * 32},
        "anonymous": {"is_anonymous": True},
        "role": {"role": "service_role"},
        "future_iat": {"iat": int(time()) + 120},
        "invalid_iat": {"iat": False},
        "invalid_nbf": {"nbf": "1"},
        "missing_sub": {"missing": "sub"},
        "nil_sub": {"sub": "00000000-0000-0000-0000-000000000000"},
        "recovery": {"amr": [{"method": "recovery", "timestamp": int(time())}]},
        "mixed_recovery": {"amr": ["password", "recovery"]},
        "bad_amr": {"amr": [None]},
        "noncanonical_sub": {"sub": uuid4().hex},
        "malformed_exp": {"exp": str(int(time()) + 60)},
    }

    async def run():
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(lambda _: httpx.Response(200, json={"keys": [key]}))
        ) as client:
            verifier = SupabaseVerifier(Settings(supabase_url=ORIGIN), client)
            with pytest.raises(InvalidAuthentication):
                await verifier.verify(sign(**options[case]))

    asyncio.run(run())


def test_cache_rotation_and_outage(signer, monkeypatch):
    key, sign = signer
    clock = 100
    calls = 0
    keys = [key]
    unavailable = False
    monkeypatch.setattr("classroom.auth.monotonic", lambda: clock)
    owner = uuid4()

    async def endpoint(request):
        nonlocal calls
        assert str(request.url) == f"{ISSUER}/.well-known/jwks.json"
        calls += 1
        await asyncio.sleep(0)
        if unavailable:
            raise httpx.ConnectError("internal synthetic network details")
        return httpx.Response(200, json={"keys": keys})

    async def run():
        nonlocal clock, unavailable
        async with httpx.AsyncClient(transport=httpx.MockTransport(endpoint)) as client:
            verifier = SupabaseVerifier(Settings(supabase_url=ORIGIN), client)
            token = sign(sub=str(owner))
            principals = await asyncio.gather(*(verifier.verify(token) for _ in range(12)))
            assert {p.learner_id for p in principals} == {owner}
            assert calls == 1
            clock += 6
            keys[:] = [{**key, "kid": "rotated"}]
            assert (await verifier.verify(sign(kid="rotated", sub=str(owner)))).learner_id == owner
            assert calls == 2
            with pytest.raises(InvalidAuthentication):
                await verifier.verify(token)
            clock += 301
            unavailable = True
            with pytest.raises(AuthenticationUnavailable, match="^$"):
                await verifier.verify(sign(kid="rotated"))
            assert calls == 3

    asyncio.run(run())


def test_authenticated_account_provisioning_and_isolation(business_db, signer, caplog):
    key, sign = signer
    owner, other = uuid4(), uuid4()
    token = sign(sub=str(owner))
    headers = {"Authorization": f"Bearer {token}"}
    url = business_db[1]

    async def run():
        settings = Settings(
            supabase_url=ORIGIN, database_url=url.render_as_string(hide_password=False)
        )
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(lambda _: httpx.Response(200, json={"keys": [key]}))
        ) as jwks:
            app = create_app(settings, verifier=SupabaseVerifier(settings, jwks))
            async with (
                app.router.lifespan_context(app),
                httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=app), base_url="http://test"
                ) as client,
            ):
                missing = await client.get("/v1/me")
                assert missing.status_code == 401
                assert missing.headers["www-authenticate"] == "Bearer"
                rejected = await client.get("/v1/me", headers={"Authorization": "Bearer invalid"})
                assert rejected.status_code == 401
                responses = await asyncio.gather(
                    *(client.get("/v1/me", headers=headers) for _ in range(8))
                )
                for response in responses:
                    assert response.json() == {"learner_id": str(owner), "status": "active"}
                    assert response.headers["cache-control"] == "private, no-store"
                async with open_business_database(url) as sessions:
                    async with sessions.begin() as session:
                        await session.execute(
                            update(Learner).where(Learner.id == owner).values(memory_epoch=7)
                        )
                    await client.get("/v1/me", headers=headers)
                    async with sessions.begin() as session:
                        row = await session.get(Learner, owner)
                        assert row.memory_epoch == 7
                        row.account_status = "inactive"
                rejected = await client.get("/v1/me", headers=headers)
                assert rejected.status_code == 403
                result = await client.get(
                    f"/v1/me?learner_id={owner}",
                    headers={"Authorization": "Bearer " + sign(sub=str(other))},
                )
                assert result.json()["learner_id"] == str(other)
                assert result.status_code == 200
        assert token not in caplog.text

    run_case(business_db, run)


def test_rotation_timeout_stays_unavailable_during_backoff(signer, monkeypatch):
    key, sign = signer
    clock = 100
    monkeypatch.setattr("classroom.auth.monotonic", lambda: clock)
    calls = 0

    async def endpoint(_request):
        nonlocal calls
        calls += 1
        if calls == 2:
            await asyncio.Event().wait()
        return httpx.Response(200, json={"keys": [key]})

    async def run():
        nonlocal clock
        async with httpx.AsyncClient(transport=httpx.MockTransport(endpoint)) as client:
            config = Settings(supabase_url=ORIGIN, supabase_auth_timeout_seconds=0.1)
            verifier = SupabaseVerifier(config, client)
            token = sign()
            principal = await verifier.verify(token)
            clock += 6
            for _ in range(2):
                with pytest.raises(AuthenticationUnavailable):
                    await verifier.verify(sign(kid="rotating"))
            assert calls == 2
            assert await verifier.verify(token) == principal
            clock += 6
            with pytest.raises(InvalidAuthentication):
                await verifier.verify(sign(kid="unknown"))
            assert calls == 3

    asyncio.run(run())
