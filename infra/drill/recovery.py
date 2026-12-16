"""Opt-in Docker Desktop rehearsal. Never consumes supplied URLs, keys or database paths."""

import argparse
import ast
import io
import json
import os
import re
import secrets
import shutil
import subprocess
import tarfile
import tempfile
from contextlib import contextmanager
from pathlib import Path
from time import perf_counter, sleep
from uuid import uuid4

from drill_crypto import check_rejections, decrypt, seal
from run import DOCKER, HERE, ROOT

REVISIONS = {
    "current": "cf69f8f97777666c1cd0445da8741f3b8609b0f3",
    "prior": "d5a5d4bbefc3826b885fcee552b34134a2d7c0c5",
}
PG = "postgres:18.7-bookworm"
SCHEMA = "0023_mock_exam_attempts"


def archive(root: Path, revision: str):
    tree = subprocess.check_output(
        ["git", "archive", revision, "apps/api", "infra/staging/api.Dockerfile"],
        cwd=ROOT,
        timeout=60,
    )
    with tarfile.open(fileobj=io.BytesIO(tree)) as source:
        source.extractall(root, filter="data")


def probe_files(folder: Path, api: Path):
    folder.mkdir()
    shutil.copy(HERE / "recovery_case.py", folder)
    shutil.copy(api / "tests/workflow_support.py", folder)
    nodes = ast.parse((api / "tests/conftest.py").read_text(encoding="utf8")).body
    quiz = next(
        n for n in nodes if isinstance(n, ast.FunctionDef) and n.name == "quiz_payload"
    )
    (folder / "quiz.json").write_text(
        json.dumps(ast.literal_eval(quiz.body[0].value)), encoding="ascii"
    )


def docker(*args, payload=b"", env=None, timeout=180):
    return subprocess.run(
        [*DOCKER, *args],
        input=payload,
        capture_output=True,
        check=True,
        env={**os.environ, **(env or {})},
        timeout=timeout,
    ).stdout


class Drill:
    revisions = REVISIONS

    def __init__(self, folder: Path):
        self.name = "classdr" + uuid4().hex
        self.label = "classroom.drill=" + self.name
        self.folder = folder
        self.file = ROOT / "logs/drill" / (self.name + "-recovery.json")
        self.file.parent.mkdir(parents=True, exist_ok=True)
        self.report = {
            "project": self.name,
            "schema": SCHEMA,
            "images": {},
            "steps": [],
            "cleanup": [],
            "passed": False,
        }
        self.resources = []
        self.data = {"owner": str(uuid4()), "other": str(uuid4())}

    def save(self):
        self.file.write_text(json.dumps(self.report, indent=2), encoding="ascii")

    @contextmanager
    def step(self, name):
        print(name, flush=True)
        record = {"stage": name}
        self.report["steps"].append(record)
        start = perf_counter()
        try:
            yield record
            record["ok"] = True
        except BaseException as exc:
            record.update(
                ok=False,
                error=type(exc).__name__,
                exit=getattr(exc, "returncode", None),
            )
            if isinstance(exc, subprocess.CalledProcessError):
                lines = re.findall(
                    rb'File "/probe/recovery_case.py", line ([0-9]+)', exc.stderr or b""
                )
                record["probe_lines"] = [int(line) for line in lines[-5:]]
            raise
        finally:
            record["seconds"] = round(perf_counter() - start, 3)
            self.save()

    def build(self, role, rev):
        root = self.folder / role
        archive(root, rev)
        if role == "current":
            probe_files(self.folder / "probe", root / "apps/api")
        tag = self.name + ":" + role
        self.resources.append(("image", tag))
        docker(
            "build",
            "--label",
            self.label,
            "--label",
            "org.opencontainers.image.revision=" + rev,
            "-t",
            tag,
            "-f",
            root / "infra/staging/api.Dockerfile",
            root / "apps/api",
            timeout=900,
        )
        identity, user, actual = (
            docker(
                "image",
                "inspect",
                "--format",
                "{{.Id}} {{.Config.User}} "
                '{{index .Config.Labels "org.opencontainers.image.revision"}}',
                tag,
            )
            .decode()
            .split()
        )
        if user != "classroom" or actual != rev:
            raise RuntimeError("unexpected build")
        self.report["images"][role] = {"revision": rev, "id": identity, "user": user}

    def database(self, side):
        name = self.name + "-" + side
        for kind, options in (("network", ["--internal"]), ("volume", [])):
            self.resources.append((kind, name))
            docker(kind, "create", *options, "--label", self.label, name)
            # Docker can return a pre-existing named volume on create.
            if (
                docker(
                    kind,
                    "inspect",
                    "--format",
                    '{{index .Labels "classroom.drill"}}',
                    name,
                )
                .decode()
                .strip()
                != self.name
            ):
                raise RuntimeError("unexpected resource owner")
        password = secrets.token_hex(24)
        self.resources.append(("container", name))
        docker(
            "run",
            "-d",
            "--name",
            name,
            "--label",
            self.label,
            "--network",
            name,
            "--network-alias",
            "db",
            "-v",
            name + ":/var/lib/postgresql",
            "-e",
            "POSTGRES_PASSWORD",
            "-e",
            "POSTGRES_USER=drill",
            "-e",
            "POSTGRES_DB=drill",
            PG,
            env={"POSTGRES_PASSWORD": password},
        )
        for _ in range(60):
            try:
                docker(
                    "exec",
                    name,
                    "pg_isready",
                    "-h",
                    "127.0.0.1",
                    "-U",
                    "drill",
                    "-d",
                    "drill",
                    timeout=10,
                )
                return name, "postgresql+psycopg://drill:" + password + "@db/drill"
            except subprocess.CalledProcessError as exc:
                if exc.returncode not in (1, 2):
                    raise
                sleep(1)
        raise TimeoutError("database startup")

    def phase(self, db, stage, role="current"):
        name, url = db
        with self.step(name.split("-")[-1] + " " + role + " " + stage) as record:
            container = self.name + "-" + uuid4().hex[:10]
            self.resources.append(("container", container))
            output = docker(
                "run",
                "--rm",
                "-i",
                "--name",
                container,
                "--label",
                self.label,
                "--network",
                name,
                "-v",
                str(self.folder / "probe") + ":/probe:ro",
                "-e",
                "PYTHONPATH=/probe:/app",
                "-e",
                "DATABASE_URL",
                self.report["images"][role]["id"],
                "python",
                "/probe/recovery_case.py",
                stage,
                env={"DATABASE_URL": url},
                payload=json.dumps(self.data).encode(),
            )
            self.resources.pop()
            record["container_exit"] = 0
            self.data = json.loads(
                next(
                    line[7:]
                    for line in output.splitlines()
                    if line.startswith(b"RESULT=")
                )
            )
            record["process_max_rss_kib"] = int(self.data.pop("rss_kib"))
            if stage not in ("withdraw", "reconcile"):
                record["live_ready_queue"] = self.data["health"]
            record["db_memory"] = (
                docker("stats", "--no-stream", "--format", "{{.MemUsage}}", name)
                .decode()
                .strip()
            )

    def cleanup(self):
        ok = True
        for kind, name in reversed(self.resources):
            try:
                field = "Labels" if kind in ("network", "volume") else "Config.Labels"
                label = (
                    docker(
                        kind,
                        "inspect",
                        "--format",
                        "{{index ." + field + ' "classroom.drill"}}',
                        name,
                    )
                    .decode()
                    .strip()
                )
                if label != self.name:
                    raise ValueError("label mismatch")
                if kind == "container":
                    docker("stop", "-t", "20", name)
                docker(kind, "rm", name)
                status = "removed"
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                status = type(exc).__name__
                ok = False
            self.report["cleanup"].append([kind, name, status])
        return ok

    def execute(self):
        with self.step("desktop linux"):
            if docker("info", "--format", "{{.OSType}}").strip() != b"linux":
                raise RuntimeError("requires Linux engine")
        for role, rev in self.revisions.items():
            with self.step("build " + role):
                self.build(role, rev)
        with self.step("source database"):
            src = self.database("source")
        self.phase(src, "seed")
        self.phase(src, "paused", "prior")
        self.phase(src, "paused")
        self.report["paused_rollback"] = True
        # All application processes have exited. Both schemas share one database.
        aad = json.dumps(
            [self.name, SCHEMA, self.report["images"]], sort_keys=True
        ).encode()
        key = os.urandom(32)
        path = self.folder / "snapshot.gcm"
        snapshot = perf_counter()
        with self.step("consistent dump and encryption") as record:
            dump = docker(
                "exec",
                src[0],
                "pg_dump",
                "-Fc",
                "--no-owner",
                "--no-acl",
                "-U",
                "drill",
                "-d",
                "drill",
            )
            if not dump.startswith(b"PGDMP"):
                raise ValueError("invalid dump")
            path.write_bytes(seal(dump, key, aad))
            del dump
            record["encrypted_bytes"] = path.stat().st_size
        with self.step("reject alteration truncation wrong key and context"):
            check_rejections(path.read_bytes(), key, aad)
        self.phase(src, "withdraw")
        with self.step("fresh target"):
            dst = self.database("target")
        start = perf_counter()
        self.report["snapshot_age_seconds"] = round(start - snapshot, 3)
        with self.step("decrypt and transactional restore"):
            docker(
                "exec",
                "-i",
                dst[0],
                "pg_restore",
                "--exit-on-error",
                "--single-transaction",
                "--no-owner",
                "--no-acl",
                "-U",
                "drill",
                "-d",
                "drill",
                payload=decrypt(path.read_bytes(), key, aad),
            )
        self.phase(dst, "reconcile")
        self.phase(dst, "recover")
        self.report["through_validation_seconds"] = round(perf_counter() - start, 3)
        self.phase(dst, "completed", "prior")
        self.phase(dst, "completed")
        self.report["completed_rollback"] = True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true", required=True)
    parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        drill = Drill(Path(folder))
        print(drill.file, flush=True)
        try:
            drill.execute()
        except Exception as exc:  # noqa: BLE001 - suppress raw Docker errors at the report boundary
            drill.report["failure"] = type(exc).__name__
        finally:
            started = perf_counter()
            clean = drill.cleanup()
            drill.report["cleanup_seconds"] = round(perf_counter() - started, 3)
            drill.report["passed"] = clean and drill.report.get(
                "completed_rollback", False
            )
            drill.save()
    return 0 if drill.report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
