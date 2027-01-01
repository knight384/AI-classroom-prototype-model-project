"""Supabase access-token verification through a fixed, bounded JWKS cache."""

import asyncio
import json
import re
from dataclasses import dataclass
from time import monotonic
from typing import Protocol
from uuid import UUID

import httpx
import jwt

from classroom.config import Settings

_KEY_ID = re.compile(r"[A-Za-z0-9_-]{1,128}")
_KEY_TYPES = {"ES256": "EC", "RS256": "RSA"}


@dataclass(frozen=True, slots=True)
class Principal:
    learner_id: UUID


class InvalidAuthentication(Exception):
    pass


class AuthenticationUnavailable(Exception):
    pass


class TokenVerifier(Protocol):
    async def verify(self, token: str) -> Principal: ...


class SupabaseVerifier:
    def __init__(self, config: Settings, client: httpx.AsyncClient):
        self._config = config
        self._client = client
        self._keys: dict[str, jwt.PyJWK] = {}
        self._expires = 0.0
        self._next_fetch = 0.0
        self._fetch_failed = False
        self._lock = asyncio.Lock()

    async def _fetch(self) -> dict[str, jwt.PyJWK]:
        payload = bytearray()
        async with asyncio.timeout(self._config.supabase_auth_timeout_seconds):
            async with self._client.stream(
                "GET", self._config.auth_jwks_url, follow_redirects=False
            ) as response:
                response.raise_for_status()
                async for chunk in response.aiter_bytes(chunk_size=8192):
                    payload.extend(chunk)
                    if len(payload) > 65536:
                        raise ValueError("JWKS response too large")
        data = json.loads(payload)
        if not isinstance(data, dict) or not isinstance(data.get("keys"), list):
            raise ValueError("Invalid JWKS")
        source = data["keys"]
        if len(source) > 32:
            raise ValueError("Too many signing keys")
        keys = {}
        for item in source:
            if not isinstance(item, dict):
                continue
            alg, kid = item.get("alg"), item.get("kid")
            if (
                not isinstance(alg, str)
                or alg not in self._config.supabase_jwt_algorithms
                or not isinstance(kid, str)
                or not _KEY_ID.fullmatch(kid)
                or item.get("kty") != _KEY_TYPES[alg]
                or item.get("use", "sig") != "sig"
                or (alg == "ES256" and item.get("crv") != "P-256")
                or (item.get("key_ops") is not None and item["key_ops"] != ["verify"])
            ):
                continue
            key = jwt.PyJWK.from_dict(item, algorithm=alg)
            if alg == "RS256" and key.key.key_size < 2048:
                continue
            if kid in keys:
                raise ValueError("Duplicate signing key")
            keys[kid] = key
        return keys

    async def _get_key(self, kid: str, alg: str) -> jwt.PyJWK:
        async with self._lock:
            now = monotonic()
            key = self._keys.get(kid)
            if now >= self._expires or key is None:
                if now >= self._next_fetch:
                    self._next_fetch = now + 5
                    try:
                        self._keys = await self._fetch()
                    except (
                        httpx.HTTPError,
                        TimeoutError,
                        ValueError,
                        TypeError,
                        RecursionError,
                        jwt.PyJWTError,
                    ):
                        self._fetch_failed = True
                        raise AuthenticationUnavailable from None
                    self._fetch_failed = False
                    self._expires = monotonic() + self._config.supabase_jwks_ttl_seconds
                    key = self._keys.get(kid)
                elif now >= self._expires or self._fetch_failed:
                    raise AuthenticationUnavailable
            if key is None or key.algorithm_name != alg:
                raise InvalidAuthentication
            return key

    async def verify(self, token: str) -> Principal:
        if len(token) > 8192 or token.count(".") != 2:
            raise InvalidAuthentication
        try:
            header = jwt.get_unverified_header(token)
            alg, kid = header.get("alg"), header.get("kid")
            if (
                not isinstance(alg, str)
                or alg not in self._config.supabase_jwt_algorithms
                or not isinstance(kid, str)
                or not _KEY_ID.fullmatch(kid)
                or any(name in header for name in ("jku", "x5u", "jwk", "crit"))
            ):
                raise InvalidAuthentication
            key = await self._get_key(kid, alg)
            verified = jwt.decode(
                token,
                key.key,
                algorithms=[alg],
                issuer=self._config.auth_issuer,
                audience=self._config.supabase_jwt_audience,
                options={"require": ["iss", "aud", "exp", "sub", "role"]},
            )
            # Recovery proof authorizes password replacement only, even on direct API calls.
            methods = verified.get("amr", [])
            if not isinstance(methods, list):
                raise InvalidAuthentication
            for entry in methods:
                method = entry.get("method") if isinstance(entry, dict) else entry
                if not isinstance(method, str) or not method or method == "recovery":
                    raise InvalidAuthentication
            if (
                verified["role"] != "authenticated"
                or verified.get("is_anonymous", False) is not False
                or any(
                    type(verified[name]) is not int
                    for name in ("exp", "nbf", "iat")
                    if name in verified
                )
            ):
                raise InvalidAuthentication
            subject = UUID(verified["sub"])
            if not subject.int or str(subject) != verified["sub"].lower():
                raise InvalidAuthentication
            return Principal(subject)
        except (jwt.PyJWTError, ValueError, TypeError, OverflowError, RecursionError):
            raise InvalidAuthentication from None
