"""Windows-only local Compose rehearsal. Use --check to render without the daemon."""

import argparse
import json
import os
import secrets
import shutil
import socket
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from preflight import origin, preflight, save_failure

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WEB = ROOT / "apps/web"
DOCKER = ["docker", "--context", "desktop-linux"]


def execute(command, *, capture=False, **kwargs):
    start = perf_counter()
    result = subprocess.run(
        command,
        check=False,
        stdout=subprocess.PIPE if capture else None,
        text=True,
        **kwargs,
    )
    print(
        command[0],
        command[3] if len(command) > 3 else "",
        result.returncode,
        round(perf_counter() - start, 3),
        "seconds",
        flush=True,
    )
    result.check_returncode()
    return result.stdout if capture else ""


def prepare(folder):
    keys = folder / "keys"
    keys.mkdir()
    fixture = folder / "fixture"
    fixture.mkdir()
    shutil.copy(HERE / "fixture.py", fixture)
    for module in (
        "browser_server",
        "test_persistence",
        "conftest",
        "test_adaptive",
        "workflow_support",
    ):
        shutil.copy(ROOT / f"apps/api/tests/{module}.py", fixture)
    source = (WEB / "tests/browser/provider.mjs").read_text(encoding="utf8")
    if source.count("http://127.0.0.1:") != 1:
        raise RuntimeError("review changed browser fixture")
    (folder / "provider.mjs").write_text(
        source.replace("http://127.0.0.1:", "http://api:"), encoding="utf8"
    )
    (folder / "empty").touch()


def verify(spec, project, port):
    if spec["name"] != project or not project.startswith("classdr"):
        raise RuntimeError("project mismatch")
    services = spec["services"]
    if set(services) != {
        "db",
        "migrations",
        "checkpoint-init",
        "api",
        "worker",
        "web",
        "ingress",
    }:
        raise RuntimeError("unexpected service set")
    for name, service in services.items():
        if name != "ingress" and set(service["networks"]) != {"default"}:
            raise RuntimeError("private services must remain internal")
        if name != "ingress" and service.get("ports"):
            raise RuntimeError("unexpected host port")
        if (
            service.get("privileged")
            or service.get("network_mode")
            or service.get("build")
        ):
            raise RuntimeError("unexpected capabilities")
        if name != "db" and not service["image"].startswith(project + "-"):
            raise RuntimeError("foreign image")
        if any("GEMINI" in k for k in service.get("environment", {})):
            raise RuntimeError("live provider forbidden")
    if services["db"]["image"] != "postgres:18.7-bookworm":
        raise RuntimeError("unexpected database")
    for name, dependency, condition in (
        ("migrations", "db", "service_healthy"),
        ("checkpoint-init", "migrations", "service_completed_successfully"),
        ("api", "checkpoint-init", "service_completed_successfully"),
        ("worker", "checkpoint-init", "service_completed_successfully"),
        ("ingress", "web", "service_healthy"),
        ("web", "worker", "service_healthy"),
        ("web", "api", "service_healthy"),
    ):
        if services[name]["depends_on"][dependency]["condition"] != condition:
            raise RuntimeError("startup order changed")
    edge = spec["networks"]["edge"]
    ingress = services["ingress"]
    if (
        edge.get("internal")
        or edge.get("external")
        or edge["driver"] != "bridge"
        or edge["name"] != project + "_edge"
        or set(ingress["networks"]) != {"default", "edge"}
        or ingress["networks"]["edge"].get("gw_priority") != 1
        or services["web"]["environment"]["AUTH_APP_ORIGIN"] != origin(port)
    ):
        raise RuntimeError("invalid ingress topology or browser origin")
    [mapping] = ingress["ports"]
    if mapping["target"] != 3000 or mapping["protocol"] != "tcp":
        raise RuntimeError("unexpected container port")
    if mapping["host_ip"] != "127.0.0.1" or int(mapping["published"]) != port:
        raise RuntimeError("unexpected bind")
    if (
        services["worker"]["deploy"]["replicas"] != 1
        or not services["worker"]["healthcheck"]
    ):
        raise RuntimeError("worker topology changed")
    if (
        spec["volumes"]["data"]["name"] != project + "_data"
        or not spec["networks"]["default"]["internal"]
    ):
        raise RuntimeError("resource isolation required")


def record_zones(compose, folder):
    """Inspect a fresh interpreter in the API container, never the serving process."""
    program = """
import json
from pathlib import Path
import zoneinfo

def available(name):
    try:
        zoneinfo.ZoneInfo.no_cache(name)
    except zoneinfo.ZoneInfoNotFoundError:
        return False
    return True

names = ("Asia/Calcutta", "Asia/Kolkata", "UTC")
data = {name: {"system_file": any((Path(root)/name).is_file() for root in zoneinfo.TZPATH),
               "runtime": available(name)} for name in names}
zoneinfo.reset_tzpath(())
for name in names:
    data[name]["package"] = available(name)
print(json.dumps(data))
"""
    raw = compose("exec", "-T", "api", "python", "-c", program, capture=True)
    data = json.loads(raw)
    fields = {"system_file", "runtime", "package"}
    if (
        not isinstance(data, dict)
        or set(data) != {"Asia/Calcutta", "Asia/Kolkata", "UTC"}
        or any(
            not isinstance(row, dict)
            or set(row) != fields
            or any(type(value) is not bool for value in row.values())
            for row in data.values()
        )
    ):
        raise RuntimeError("Unexpected timezone diagnostic format")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "zones.json").write_text(json.dumps(data, indent=2), encoding="utf8")
    print("API timezone evidence", folder / "zones.json", flush=True)


def run(folder, check, focused=False, *, audit=None):
    project = audit.project if audit else "classdr" + uuid4().hex
    build_root = audit.root if audit else ROOT
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    prepare(folder)
    print("Project", project, "loopback port", port, flush=True)
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("COMPOSE_", "DOCKER_", "DR_"))
    }
    client_env = env.copy()
    env.update(
        DR_NAME=project,
        DR_DIR=folder.as_posix(),
        DR_PORT=str(port),
        DR_PASSWORD=secrets.token_hex(24),
        DR_SIGNING=secrets.token_hex(32),
    )
    cmd = [
        *DOCKER,
        "compose",
        "--env-file",
        folder / "empty",
        "-p",
        project,
        "-f",
        HERE / "compose.yaml",
    ]

    def compose(*args, capture=False):
        return execute(
            [*cmd, *args], env=env, capture=capture, timeout=15 if capture else None
        )

    verify(
        json.loads(compose("config", "--format", "json", capture=True)), project, port
    )
    print("Verified requested mapping", origin(port), "-> ingress:3000/tcp -> web:3000")
    if audit:
        audit.report["loopback_port"] = port
    if check:
        return
    if audit:
        audit.stage("Docker Desktop Linux engine")

    def docker(*args, **kwargs):
        return execute(
            [*DOCKER, *args],
            env=client_env,
            timeout=15 if kwargs.get("capture") else None,
            **kwargs,
        )

    docker(
        "info",
        "--format",
        "{{.ServerVersion}} {{.OSType}} {{.Architecture}} {{.MemTotal}}",
    )
    if docker(
        "image",
        "ls",
        "-q",
        "--filter",
        "reference=" + project + "-*:local",
        capture=True,
    ).strip():
        raise RuntimeError("image collision")
    for resource in ("volume", "network"):
        if docker(
            resource, "ls", "-q", "--filter", "name=" + project, capture=True
        ).strip():
            raise RuntimeError("resource collision")
    if docker(
        "ps",
        "-aq",
        "--filter",
        "label=com.docker.compose.project=" + project,
        capture=True,
    ).strip():
        raise RuntimeError("project collision")
    client = Path(os.getenv("DRILL_WEB_TESTS", WEB)).resolve()
    for original in [
        WEB / "package-lock.json",
        WEB / "playwright.integration.config.ts",
        *(WEB / "tests/integration").glob("*.ts"),
    ]:
        if original.read_bytes().replace(b"\r\n", b"\n") != (
            client / original.relative_to(WEB)
        ).read_bytes().replace(b"\r\n", b"\n"):
            raise RuntimeError("browser test copy changed")
    if not (client / "node_modules/playwright/cli.js").is_file():
        raise RuntimeError("install locked web dependencies before running")
    created = []
    started = False
    try:
        for name in ("api", "web", "fixture"):
            base = "api" if name == "fixture" else name
            if audit:
                audit.stage("build " + name)
            recipe = (
                build_root / "infra" / "staging" / f"{base}.Dockerfile"
            ).read_text(encoding="utf8")
            if name == "fixture":
                recipe += "\nUSER root\nENV UV_NO_DEV=0\nRUN uv sync --locked --group dev --no-editable\nUSER classroom\n"
            tag = f"{project}-{name}:local"
            docker(
                "build",
                "--label",
                "classroom.drill=" + project,
                "-t",
                tag,
                "-f",
                "-",
                build_root / "apps" / base,
                input=recipe,
            )
            created.append(tag)
            identity = docker(
                "image",
                "inspect",
                tag,
                "--format",
                "{{.Id}} {{.Config.User}}",
                capture=True,
            ).strip()
            print(name, identity)
            if identity.split()[-1] not in {"classroom", "node"}:
                raise RuntimeError("unexpected image user")
            if audit:
                audit.image(name, identity, client_env)
        stage = "startup"
        if audit:
            audit.stage(stage)
        started = True
        compose("up", "-d", "--wait", "--wait-timeout", "240")
        compose("ps", "-a")
        if audit:
            audit.verify_running(compose, docker)
        stage = "initial host preflight"
        if audit:
            audit.stage(stage)
        preflight(compose, docker, port)
        stage = "recovery"
        if audit:
            audit.stage(stage)

        def probe():
            compose(
                "exec",
                "-T",
                "api",
                "python",
                "-c",
                "import urllib.request as u,time\nfor route in ['live','ready','queue']:\n t=time.monotonic();r=u.urlopen('http://127.0.0.1:8000/health/'+route,timeout=4);print(route,r.status,time.monotonic()-t)",
            )

        probe()
        compose(
            "exec",
            "-T",
            "db",
            "psql",
            "-U",
            "drill",
            "-d",
            "drill",
            "-c",
            "SELECT version_num FROM alembic_version; SELECT count(*) FROM checkpoint_migrations;",
        )
        compose("exec", "-T", "worker", "python", "/fixture/fixture.py", "check-lock")
        [worker_id] = compose("ps", "-q", "worker", capture=True).split()
        compose("stop", "worker")
        stopped = docker(
            "inspect",
            "--format",
            "{{.State.Status}} {{.State.ExitCode}}",
            worker_id,
            capture=True,
        ).strip()
        if stopped != "exited 0":
            raise RuntimeError("worker shutdown failed")
        if compose("ps", "-q", "--status", "running", "worker", capture=True).strip():
            raise RuntimeError("worker did not stop")
        print("LOCAL ALERT: worker stopped")
        probe()
        # No writers remain. Exercise connection loss without leaking an error body.
        compose("stop", "db")
        compose(
            "exec",
            "-T",
            "api",
            "python",
            "-c",
            """
from urllib.error import HTTPError
from urllib.request import urlopen
for route, expected in (("live",200),("ready",503),("queue",503)):
    try:
        with urlopen("http://127.0.0.1:8000/health/"+route,timeout=5) as response:
            status=response.status
    except HTTPError as exc:
        status=exc.code
    print(route,status)
    if status!=expected:
        raise RuntimeError("unexpected outage response")
""",
        )
        compose("up", "-d", "--wait", "--wait-timeout", "120", "--no-deps", "db")
        compose(
            "exec",
            "-T",
            "api",
            "python",
            "-c",
            """
import time
from urllib.request import urlopen
from urllib.error import URLError
deadline=time.monotonic()+45
while True:
    try:
        with urlopen("http://127.0.0.1:8000/health/ready",timeout=4) as reply:
            if reply.status==200:
                break
    except URLError:
        if time.monotonic()>=deadline:
            raise RuntimeError("API failed to reconnect") from None
        time.sleep(1)
""",
        )
        probe()
        compose("start", "worker")
        compose("restart", "api")
        compose(
            "up", "-d", "--wait", "--wait-timeout", "120", "--no-deps", "api", "worker"
        )
        probe()
        ids = compose("ps", "-q", capture=True).split()
        if not ids:
            raise RuntimeError("missing project containers")
        docker("stats", "--no-stream", *ids)
        stage = "pre-browser host preflight"
        if audit:
            audit.stage(stage)
        preflight(compose, docker, port)
        stage = "API timezone diagnostics"
        if audit:
            audit.stage(stage)
        evidence = ROOT / "logs" / "drill" / project
        record_zones(compose, evidence)
        stage = "Playwright focused" if focused else "Playwright"
        print(stage, "failure summaries", evidence, flush=True)
        selection = (
            [
                "--grep",
                "manual flashcards can be reopened|private examination goals survive",
            ]
            if focused
            else []
        )
        browser = audit.browser if audit else execute
        browser(
            [
                "node",
                "node_modules/playwright/cli.js",
                "test",
                "--config",
                "playwright.integration.config.ts",
                "--workers",
                "1",
                "--reporter=json" if audit else "--reporter=list",
                *selection,
                "--output",
                folder / "results",
            ],
            cwd=client,
            env={
                **client_env,
                "DRILL_EVIDENCE": str(evidence),
                "BROWSER_EXTERNAL_SERVERS": "1",
                "BROWSER_WEB_PORT": str(port),
                "CI": "1",
            },
        )
        if audit:
            audit.stage("final health")
        probe()
        compose(
            "exec",
            "-T",
            "db",
            "psql",
            "-U",
            "drill",
            "-d",
            "drill",
            "-c",
            "SELECT state,count(*),avg(updated_at-created_at) AS mean_elapsed FROM jobs GROUP BY state;",
        )
    except Exception as exc:
        if started:
            try:
                save_failure(
                    ROOT / "logs" / "drill", project, port, compose, docker, stage, exc
                )
            except OSError as failure:
                print("Failed to persist diagnostics", type(failure).__name__)
        raise
    finally:
        if started:
            compose("down", "--volumes", "--timeout", "40")
            if audit:
                audit.report["down"] = True
        for tag in created:
            label = docker(
                "image",
                "inspect",
                tag,
                "--format",
                '{{index .Config.Labels "classroom.drill"}}',
                capture=True,
            ).strip()
            if label == project:
                docker("image", "rm", tag)
                if audit:
                    audit.report["removed_tags"].append(
                        tag.removeprefix(project + "-").split(":")[0]
                    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--run", action="store_true")
    parser.add_argument(
        "--focused",
        action="store_true",
        help="Only mobile deck review and examination goal scenarios",
    )
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="classroom-drill-") as temp:
        run(Path(temp), args.check, args.focused)
