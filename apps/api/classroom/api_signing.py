"""Domain-separated signing for assessment gates and paginated reads."""

import base64
import hashlib
import hmac
import json
from datetime import datetime, timedelta
from uuid import UUID

from cryptography.fernet import Fernet, InvalidToken

from classroom.job_contracts import JobError

GATE_LIFETIME = timedelta(minutes=30)


class ClassroomSigner:
    def __init__(self, key: bytes):
        self._key = key

    def _mac(self, purpose: str, owner: UUID, payload: str) -> str:
        message = f"v1:{purpose}:{owner}:{payload}".encode()
        return hmac.new(self._key, message, hashlib.sha256).hexdigest()

    def gate(self, owner: UUID, lesson: UUID, gate_id: UUID, expiry: datetime) -> str:
        payload = f"{lesson}:{gate_id}:{expiry.isoformat()}"
        return f"v1.{self._mac('gate', owner, payload)}"

    def verify_gate(
        self, token: str, owner: UUID, lesson: UUID, gate_id: UUID, expiry: datetime
    ) -> bool:
        return token.isascii() and hmac.compare_digest(
            token, self.gate(owner, lesson, gate_id, expiry)
        )

    def _cursor_cipher(self, scope: str, owner: UUID) -> Fernet:
        material = bytes.fromhex(self._mac("cursor", owner, scope))
        return Fernet(base64.urlsafe_b64encode(material))

    def cursor(
        self, scope: str, owner: UUID, timestamp: datetime, tie: UUID, epoch: int = 0
    ) -> str:
        raw = json.dumps([timestamp.isoformat(), str(tie), epoch], separators=(",", ":")).encode()
        return "v1." + self._cursor_cipher(scope, owner).encrypt(raw).decode()

    def read_cursor(
        self, token: str | None, scope: str, owner: UUID, epoch: int = 0
    ) -> tuple[datetime, UUID] | None:
        if token is None:
            return None
        try:
            if len(token) > 512 or not token.startswith("v1.") or not token.isascii():
                raise ValueError
            raw = self._cursor_cipher(scope, owner).decrypt(token[3:].encode())
            timestamp, tie, cursor_epoch = json.loads(raw)
            stamp = datetime.fromisoformat(timestamp)
            if stamp.tzinfo is None or cursor_epoch != epoch:
                raise ValueError
            return stamp, UUID(tie)
        except (ValueError, TypeError, InvalidToken):
            raise JobError("invalid_cursor") from None
