import json
import os
import secrets
import socket
from uuid import uuid4

import pytest


@pytest.fixture
def compact_root():
    import tempfile
    from pathlib import Path

    # Nested pytest sandbox paths can exceed the Windows migration filename limit.
    with tempfile.TemporaryDirectory() as root:
        yield Path(root)


@pytest.mark.skipif(
    not os.getenv("DR_PG_BIN"), reason="requires disposable native PostgreSQL binaries"
)
@pytest.mark.parametrize("candidate", [False, True])
def test_cold_application_stages(tmp_path, monkeypatch, compact_root, candidate):
    import subprocess
    import sys

    from conftest import quiz_payload
    from recovery import REVISIONS, archive, probe_files
    from recovery_case import Config, command, exercise, run_database_task
    from restore_drill import cluster, snapshot

    # Native rehearsal migrates the checkout. Pinned container archives still use 0023.
    head = "0024_presentation_preferences"
    quiz = quiz_payload.__wrapped__()
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    secret = secrets.token_hex(24)
    monkeypatch.setenv(
        "DATABASE_URL",
        f"postgresql+psycopg://classroom:{secret}@127.0.0.1:{port}/postgres",
    )
    data = {"owner": str(uuid4()), "other": str(uuid4())}
    prior = compact_root / "old"
    if candidate:
        data["candidate"] = True
    archive(prior, REVISIONS["current" if candidate else "prior"])
    probe_files(prior / "probe", prior / "apps/api")

    def rollback(stage):
        subprocess.run(
            [
                sys.executable,
                "-c",
                """
import json, sys, pathlib
from recovery_case import run_database_task, exercise
import classroom.http.main as app
assert pathlib.Path(app.__file__).resolve().is_relative_to(pathlib.Path.cwd())
data,quiz=json.load(sys.stdin)
run_database_task(exercise(sys.argv[1],data,quiz,expected_schema=sys.argv[2]),postgres=True)
""",
                stage,
                head,
            ],
            cwd=prior / "apps/api",
            input=json.dumps([data, quiz]).encode(),
            env={**os.environ, "PYTHONPATH": str(prior / "probe")},
            check=True,
            timeout=120,
        )

    def step(name):
        return run_database_task(
            exercise(name, json.loads(json.dumps(data)), quiz, expected_schema=head),
            postgres=True,
        )

    src, target = tmp_path / "src", tmp_path / "target"
    with cluster(src, port, True, secret):
        command.upgrade(Config("alembic.ini"), "head")
        data = step("seed")
        rollback("paused")
        data = step("paused")
    snapshot(src, target, True)
    with cluster(src, port, False, secret):
        withdrawn = step("withdraw")
    with cluster(target, port, False, secret):
        with pytest.raises(RuntimeError, match="incomplete"):
            step("reconcile")
        data = withdrawn
        with pytest.raises(AssertionError):
            step("recover")
        data = step("reconcile")
        data = step("recover")
        rollback("completed")
        step("completed")


def test_separate_decrypt():
    from drill_crypto import check_rejections, decrypt, seal

    key = os.urandom(32)
    data = bytes(range(256))
    blob = seal(data, key, b"stage")
    check_rejections(blob, key, b"stage")
    assert decrypt(blob, key, b"stage") == data


def test_compatible_snapshots(tmp_path):
    from recovery import REVISIONS, archive, probe_files

    for role, rev in REVISIONS.items():
        root = tmp_path / role
        archive(root, rev)
        assert (root / "infra/staging/api.Dockerfile").is_file()
        api = root / "apps/api"
        assert (api / "uv.lock").is_file()
        probe_files(root / "probe", api)
        assert len(json.loads((root / "probe/quiz.json").read_text())["questions"]) == 3


def test_cleanup_is_label_scoped(tmp_path, monkeypatch):
    import recovery

    drill = recovery.Drill(tmp_path)
    calls = []

    def fake(*args):
        calls.append(args)
        return b"unrelated" if args[-1] == "foreign" else drill.name.encode()

    monkeypatch.setattr(recovery, "docker", fake)
    drill.resources = [("volume", "owned"), ("container", "foreign")]
    assert not drill.cleanup()
    assert [call for call in calls if "inspect" not in call] == [
        ("volume", "rm", "owned")
    ]


def test_binary_handoff_and_phase_order(tmp_path, monkeypatch):
    import recovery

    monkeypatch.setattr(recovery, "ROOT", tmp_path)
    drill = recovery.Drill(tmp_path)
    phases = []
    dump = b"PGDMP" + bytes(range(256))

    def invoke(*args, payload=b"", **kwargs):
        if args[0] == "info":
            return b"linux"
        if "pg_dump" in args:
            return dump
        if "pg_restore" in args:
            assert "--single-transaction" in args and payload == dump
            assert dump not in (tmp_path / "snapshot.gcm").read_bytes()
            phases.append("restore")
            return b""
        if args[0] == "stats":
            return b"1MiB"
        assert args[0] == "run" and "--rm" in args and "-p" not in args
        phases.append(args[args.index("python") - 1] + "/" + args[-1])
        data = json.loads(payload)
        return (
            b"RESULT="
            + json.dumps(dict(data, rss_kib=12, health=[[200, 200, 200]])).encode()
        )

    monkeypatch.setattr(recovery, "docker", invoke)
    monkeypatch.setattr(drill, "database", lambda name: (name, "private"))
    monkeypatch.setattr(
        drill,
        "build",
        lambda role, rev: drill.report["images"].update({role: {"id": role}}),
    )
    drill.execute()
    assert phases == [
        "current/seed",
        "prior/paused",
        "current/paused",
        "current/withdraw",
        "restore",
        "current/reconcile",
        "current/recover",
        "prior/completed",
        "current/completed",
    ]
    evidence = drill.file.read_text()
    assert "private" not in evidence and drill.data["owner"] not in evidence
