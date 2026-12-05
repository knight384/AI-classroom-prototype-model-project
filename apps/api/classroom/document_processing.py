"""Run bounded extraction outside database transactions."""

import asyncio
import json
import os
import subprocess
import sys
from contextlib import suppress

from classroom.job_contracts import JobError
from classroom.study_extract import MAX_BYTES, MAX_CHARS
from classroom.study_office import DOCX, PPTX


async def extract_document(media: str, data: bytes) -> list[str]:
    if not data or len(data) > MAX_BYTES:
        raise JobError("unsupported_document")
    if media == "text/plain":
        try:
            text = data.decode("utf-8-sig").strip()
        except UnicodeDecodeError:
            raise JobError("unsupported_document") from None
        if (
            not text
            or len(text) > MAX_CHARS
            or any(not char.isprintable() and char not in "\n\r\t" for char in text)
        ):
            raise JobError("unsupported_document")
        return [text]
    if media not in ("application/pdf", DOCX, PPTX):
        raise JobError("unsupported_document")
    task = asyncio.create_task(asyncio.to_thread(extract_binary_subprocess, media, data))
    try:
        return await asyncio.shield(task)
    except asyncio.CancelledError:
        with suppress(JobError):
            await task
        raise


def extract_binary_subprocess(media: str, data: bytes) -> list[str]:
    try:
        result = subprocess.run(
            [sys.executable, "-m", "classroom.study_extract", media],
            input=data,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env={key: os.environ[key] for key in ("SYSTEMROOT",) if key in os.environ},
            timeout=15,
            check=False,
        )
    except subprocess.TimeoutExpired:
        raise JobError("extraction_timeout") from None
    except OSError:
        raise JobError("extraction_unavailable") from None
    if result.returncode == 2:
        raise JobError("unsupported_document")
    if result.returncode != 0:
        raise JobError("extraction_unavailable")
    return json.loads(result.stdout)
