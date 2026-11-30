import json
import os
import subprocess
import sys
from uuid import uuid4

import pytest

PROMPT = "CIRCUITS-left + CIRCUITS-right"


def invoke(backend, action, thread, *args):
    result = subprocess.run(
        [sys.executable, "-m", "experiments.checkpoint", backend, action, thread, *args],
        capture_output=True,
        text=True,
        timeout=90,  # Includes process startup and SDK imports on Windows CI.
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def test_sqlite_restarts_between_start_and_resume(tmp_path):
    args = ("--sqlite-path", str(tmp_path / "checkpoint.sqlite"))
    thread = str(uuid4())
    assert invoke("sqlite", "start", thread, *args) == {"prompt": PROMPT}
    assert invoke("sqlite", "resume", thread, *args) == {"joined": PROMPT, "answer": "B"}


@pytest.mark.postgres
@pytest.mark.skipif(not os.getenv("TEST_POSTGRES_DSN"), reason="TEST_POSTGRES_DSN missing")
def test_postgres_restarts_between_start_and_resume():
    thread = str(uuid4())
    assert invoke("postgres", "start", thread) == {"prompt": PROMPT}
    try:
        assert invoke("postgres", "resume", thread) == {"joined": PROMPT, "answer": "B"}
    finally:
        invoke("postgres", "delete", thread)
