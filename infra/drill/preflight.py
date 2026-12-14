"""Allowlisted host diagnostics. Never retain HTTP bodies, auth data or inspect dumps."""

import asyncio
import json
import subprocess
from pathlib import Path

import httpx


class Unreachable(RuntimeError):
    pass


def origin(port):
    return f"http://127.0.0.1:{port}"


def check_port(bindings, port):
    if bindings.get("3000/tcp") != [{"HostIp": "127.0.0.1", "HostPort": str(port)}]:
        raise Unreachable(
            f"Expected {origin(port)} -> ingress 3000/tcp. Effective Docker binding missing or different."
        )


async def check_http(port, seconds=20):
    url = origin(port)
    async with httpx.AsyncClient(
        trust_env=False, follow_redirects=False, timeout=4
    ) as client:
        for path, marker in (
            ("/", b"Multi-Agent Adaptive AI Classroom"),
            ("/auth/login", b'name="email"'),
        ):
            reason = "deadline exceeded"
            try:
                async with asyncio.timeout(seconds):
                    while True:
                        try:
                            reply = await client.get(url + path)
                            if (
                                reply.status_code != 200
                                or "text/html"
                                not in reply.headers.get("content-type", "")
                            ):
                                raise Unreachable(
                                    f"{url + path} expected HTML 200, received HTTP {reply.status_code}"
                                )
                            if marker not in reply.content:
                                raise Unreachable(
                                    f"{url + path} missing expected classroom content"
                                )
                            break
                        except httpx.TransportError as exc:
                            reason = type(exc).__name__
                            await asyncio.sleep(0.4)
            except TimeoutError:
                raise Unreachable(
                    f"{url + path} unavailable within {seconds}s ({reason})"
                ) from None


def state(compose):
    raw = compose("ps", "-a", "--format", "json", capture=True).strip()
    rows = (
        json.loads(raw)
        if raw.startswith("[")
        else [json.loads(line) for line in raw.splitlines()]
    )
    return [
        {k: r.get(k) for k in ("Service", "State", "Health", "ExitCode")} for r in rows
    ]


def inspect_port(compose, docker):
    ids = compose("ps", "-q", "ingress", capture=True).split()
    if len(ids) != 1:
        raise Unreachable("Expected one running ingress container")
    return (
        json.loads(
            docker(
                "inspect",
                "--format",
                "{{json .NetworkSettings.Ports}}",
                ids[0],
                capture=True,
            )
        )
        or {}
    )


def preflight(compose, docker, port):
    bindings = inspect_port(compose, docker)
    check_port(bindings, port)
    asyncio.run(check_http(port))
    print("Host verified", origin(port), "/ and /auth/login", flush=True)


def save_failure(folder: Path, project, port, compose, docker, stage, error):
    report = {
        "project": project,
        "stage": stage,
        "expected": origin(port),
        "error": type(error).__name__,
    }
    if isinstance(error, Unreachable):
        report["reason"] = str(error)
    if isinstance(error, subprocess.CalledProcessError):
        report["exit"] = error.returncode
    for name, read in (
        ("services", lambda: state(compose)),
        ("effective_ports", lambda: inspect_port(compose, docker)),
    ):
        try:
            report[name] = read()
        except (
            OSError,
            subprocess.SubprocessError,
            ValueError,
            RuntimeError,
            TypeError,
            AttributeError,
        ) as exc:
            report[name] = type(exc).__name__
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / f"{project}.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf8")
    print("Sanitized failure evidence", path, flush=True)
