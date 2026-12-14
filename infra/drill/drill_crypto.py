"""Only accepts a locally generated small synthetic dump on an anonymous pipe."""

import os
import subprocess
import sys
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def seal(dump: bytes, key: bytes, aad: bytes) -> bytes:
    nonce = os.urandom(12)
    return nonce + AESGCM(key).encrypt(nonce, dump, aad)


def decrypt(blob: bytes, key: bytes, aad: bytes) -> bytes:
    child = subprocess.run(
        [sys.executable, "-I", str(Path(__file__).resolve()), aad.hex()],
        input=key + blob,
        check=False,
        capture_output=True,
        timeout=60,
    )
    if child.returncode == 42 and not child.stdout:
        raise InvalidTag
    child.check_returncode()
    return child.stdout


def check_rejections(blob: bytes, key: bytes, aad: bytes):
    for data, secret, context in (
        (blob[:-1] + bytes([blob[-1] ^ 1]), key, aad),
        (blob[:-8], key, aad),
        (blob, os.urandom(32), aad),
        (blob, key, aad + b"x"),
    ):
        try:
            decrypt(data, secret, context)
        except InvalidTag:
            continue
        raise RuntimeError("invalid archive accepted")


if __name__ == "__main__":
    source = sys.stdin.buffer
    cipher = AESGCM(source.read(32))
    try:
        sys.stdout.buffer.write(
            cipher.decrypt(source.read(12), source.read(), bytes.fromhex(sys.argv[1]))
        )
    except InvalidTag:
        sys.exit(42)
