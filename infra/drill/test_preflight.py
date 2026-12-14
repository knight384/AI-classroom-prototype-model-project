import asyncio
import json
import socket
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from preflight import Unreachable, check_http, check_port, preflight, save_failure
from run import verify

PORT = 52317
GOOD = {"HostIp": "127.0.0.1", "HostPort": str(PORT)}


@pytest.mark.parametrize(
    "binding",
    [
        None,
        [],
        [dict(GOOD, HostIp="0.0.0.0")],
        [dict(GOOD, HostPort="3000")],
        [GOOD, GOOD],
    ],
)
def test_refuse_missing_or_unsafe_publication(binding):
    with pytest.raises(Unreachable, match="Effective Docker binding"):
        check_port({"3000/tcp": binding}, PORT)


def test_config_isolation():
    services = {
        name: {
            "image": "classdrtest-api",
            "networks": {"default": {}},
            "depends_on": {},
        }
        for name in (
            "ingress",
            "web",
            "db",
            "api",
            "worker",
            "migrations",
            "checkpoint-init",
        )
    }
    services["db"]["image"] = "postgres:18.7-bookworm"
    services["worker"].update(deploy={"replicas": 1}, healthcheck={"test": "beat"})
    services["web"]["environment"] = {"AUTH_APP_ORIGIN": "http://127.0.0.1:52317"}
    services["ingress"]["networks"]["edge"] = {"gw_priority": 1}
    mapping = {
        "host_ip": "127.0.0.1",
        "published": "52317",
        "target": 3000,
        "protocol": "tcp",
    }
    services["ingress"]["ports"] = [mapping]
    for child, parent in [
        ("migrations", "db"),
        ("checkpoint-init", "migrations"),
        ("worker", "checkpoint-init"),
        ("api", "checkpoint-init"),
        ("web", "worker"),
        ("web", "api"),
        ("ingress", "web"),
    ]:
        services[child]["depends_on"][parent] = {
            "condition": "service_completed_successfully"
            if parent in ("migrations", "checkpoint-init")
            else "service_healthy"
        }
    spec = {
        "name": "classdrtest",
        "services": services,
        "volumes": {"data": {"name": "classdrtest_data"}},
        "networks": {
            "default": {"internal": True},
            "edge": {"driver": "bridge", "name": "classdrtest_edge"},
        },
    }
    verify(spec, "classdrtest", PORT)
    for obj, k, v in [
        (mapping, "host_ip", "0.0.0.0"),
        (mapping, "target", 8000),
        (mapping, "published", "52318"),
        (services["web"]["environment"], "AUTH_APP_ORIGIN", "http://localhost:3000"),
        (spec["networks"]["edge"], "internal", True),
        (services["api"], "ports", [mapping]),
        (services["db"]["networks"], "edge", {}),
    ]:
        with pytest.MonkeyPatch.context() as patch:
            patch.setitem(obj, k, v)
            with pytest.raises(RuntimeError):
                verify(spec, "classdrtest", PORT)


@pytest.mark.parametrize("status", [200, 302, 503])
def test_real_host_http_checks_both_paths(status):
    paths = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            paths.append(self.path)
            self.send_response(200 if self.path == "/" else status)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(
                b"Multi-Agent Adaptive AI Classroom"
                if self.path == "/"
                else b'<input name="email">'
            )

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(
            target=server.serve_forever, kwargs={"poll_interval": 0.02}
        )
        thread.start()
        try:
            port = server.server_port
            if status == 200:
                preflight(
                    lambda *a, **kw: "container",
                    lambda *a, **kw: json.dumps(
                        {"3000/tcp": [dict(GOOD, HostPort=str(port))]}
                    ),
                    port,
                )
            else:
                with pytest.raises(Unreachable, match="/auth/login"):
                    asyncio.run(check_http(port))
            assert paths == ["/", "/auth/login"]
        finally:
            server.shutdown()
            thread.join()


def test_connection_refused():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        with pytest.raises(Unreachable, match="unavailable"):
            asyncio.run(check_http(sock.getsockname()[1], seconds=0.3))


def test_sanitized_evidence(tmp_path):
    def compose(*args, **kwargs):
        if "-q" in args:
            return "fixture"
        return json.dumps(
            {
                "Service": "web",
                "State": "running",
                "Command": "do not retain",
                "Labels": "do not retain",
            }
        )

    def docker(*args, **kwargs):
        return '{"3000/tcp":null}'

    with pytest.raises(Unreachable) as cause:
        preflight(compose, docker, PORT)
    save_failure(tmp_path, "classdrtest", PORT, compose, docker, "initial", cause.value)
    report = (tmp_path / "classdrtest.json").read_text()
    assert "do not retain" not in report
    assert json.loads(report)["effective_ports"] == {"3000/tcp": None}


def test_zone_probe_uses_package_without_system_alias(tmp_path):
    import os
    import subprocess
    import sys

    from run import record_zones

    def local(*args, capture):
        assert capture and args[:-1] == ("exec", "-T", "api", "python", "-c")
        return subprocess.check_output(
            [sys.executable, "-c", args[-1]],
            env={**os.environ, "PYTHONTZPATH": str(tmp_path)},
            text=True,
        )

    record_zones(local, tmp_path)
    data = json.loads((tmp_path / "zones.json").read_text())
    assert data["Asia/Calcutta"] == {
        "system_file": False,
        "runtime": True,
        "package": True,
    }
    assert data["Asia/Kolkata"] == data["Asia/Calcutta"]


def test_zone_probe_rejects_unexpected_output(tmp_path):
    from run import record_zones

    with pytest.raises(RuntimeError, match="format"):
        record_zones(lambda *args, **kwargs: '{"unapproved":"discard"}', tmp_path)
    assert not (tmp_path / "zones.json").exists()
