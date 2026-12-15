import json
import tempfile
from pathlib import Path

import candidate
import pytest
import recovery
import scout_report


def test_inputs():
    with tempfile.TemporaryDirectory() as root:
        report = candidate.sources(Path(root))
        assert report["images"]["web"]["checks"]["packages"] == 41
        assert candidate.Candidate.revisions["prior"].startswith("cf69f8f")
        assert recovery.REVISIONS["prior"].startswith("d5a5d4b")


@pytest.mark.parametrize("enabled", [False, True])
def test_scoped_scan(monkeypatch, tmp_path, enabled):
    monkeypatch.setattr(recovery, "ROOT", tmp_path)
    obj = candidate.Candidate(tmp_path)
    monkeypatch.setattr(candidate, "preflight", lambda: "v1.24.0")
    calls = []
    monkeypatch.setattr(candidate, "sources", lambda folder: {})

    def build(role, rev):
        assert rev == candidate.CURRENT
        obj.report["images"][role] = {"id": role}

    monkeypatch.setattr(obj, "build", build)
    monkeypatch.setattr(obj, "execute", lambda: build("current", candidate.CURRENT))

    def scan(image):
        calls.append(image)
        assert set(obj.report["images"]) == {"current", "web"}
        return {
            "status": "findings" if image == "current" else "complete",
            "exit": 2 if image == "current" else 0,
        }

    monkeypatch.setattr(candidate, "scan", scan)
    assert obj.verify(enabled, enabled) == (2 if enabled else 0)
    assert calls == (["current", "web"] if enabled else [])
    assert obj.report.get("recovery_verified", False) is not enabled
    assert obj.report["recovery_status"] == ("not_run" if enabled else "verified")


def test_scan_output():
    row = {
        "location": {"dependency": {"package": {"name": "libz"}, "version": "1.0"}},
        "identifiers": [{"value": "CVE-2026-12345"}],
        "severity": "High",
        "solution": "Upgrade to 1.1.2",
        "description": "private",
    }
    payload = json.dumps({"vulnerabilities": [row]})
    report = scout_report.parse(payload, 2)
    assert report["counts"] == {"high": 1}
    assert report["records"][0]["solution_versions"] == ["1.1.2"]
    assert "private" not in str(report)
    for bad, code in [
        (payload, 0),
        ('{"vulnerabilities":[]}', 2),
        (payload.replace("High", "Other"), 2),
    ]:
        with pytest.raises(ValueError):
            scout_report.parse(bad, code)


IMAGE = "sha256:" + "a" * 64


@pytest.mark.parametrize(
    ("raw", "code", "message", "expected"),
    [
        (b"", 0, b"", "empty_report"),
        (b"not-json", 0, b"secret", "invalid_json"),
        (b"[]", 0, b"", "schema"),
        (b'{"runs":[]}', 0, b"", "schema"),
        (
            b'{"scan":{"status":"failure"},"vulnerabilities":[]}',
            0,
            b"",
            "analysis_status",
        ),
        (b'{"vulnerabilities":[{}]}', 2, b"", "parser_failure"),
        (b'{"vulnerabilities":[]}', 0, b"", "analysis_status"),
        (
            b'{"scan":{"status":"success"},"vulnerabilities":[]}',
            2,
            b"",
            "exit_mismatch",
        ),
        (b"", 1, b"unauthorized secret", "authentication"),
        (b"", 1, b"dial tcp: no such host", "connectivity"),
        (b"", 1, b"unknown flag", "arguments"),
        (b"", 3, b"secret", "scanner_exit"),
        (b"", None, b"", "scanner_timeout"),
        (b'{"scan":{"status":"success"},"vulnerabilities":[]}', 0, b"", None),
        (
            b'{"vulnerabilities":[{"severity":"Unspecified","location":{"dependency":{"package":"pkg","version":"3"}},"id":"GHSA-example"}]}',
            2,
            b"",
            None,
        ),
    ],
)
def test_invocation(monkeypatch, raw, code, message, expected):
    import subprocess

    files = []

    def run(args, **kwargs):
        assert args[-1] == "local://" + IMAGE and kwargs["timeout"] == 600
        assert args[args.index("--format") + 1] == "gitlab" and "--exit-code" in args
        files.append(Path(args[args.index("--output") + 1]))
        if code is None:
            raise subprocess.TimeoutExpired(args, 600)
        files[0].write_bytes(raw)
        kwargs["stdout"].write(b"progress secret")
        kwargs["stderr"].write(message)
        return subprocess.CompletedProcess(args, code)

    monkeypatch.setattr(subprocess, "run", run)
    result = scout_report.scan(IMAGE)
    assert len(files) == 1 and not files[0].exists()
    assert "secret" not in str(result)
    assert result.get("error") == expected
    if expected:
        assert result["status"] == "incomplete" and "counts" not in result
    else:
        assert result["status"] == ("findings" if code else "complete")


def test_incomplete_cleanup(tmp_path, monkeypatch):
    monkeypatch.setattr(recovery, "ROOT", tmp_path)
    obj = candidate.Candidate(tmp_path)
    monkeypatch.setattr(candidate, "sources", lambda folder: {})
    monkeypatch.setattr(candidate, "preflight", lambda: "v1.24.0")
    monkeypatch.setattr(obj, "execute", lambda: pytest.fail("recovery invoked"))

    def build(role, rev):
        obj.resources.append(("image", obj.name + ":" + role))
        obj.report["images"][role] = {"id": role}

    monkeypatch.setattr(obj, "build", build)
    calls = []

    def scan(role):
        calls.append(role)
        return {"status": "incomplete", "error": "scanner_timeout", "exit": None}

    monkeypatch.setattr(candidate, "scan", scan)
    assert obj.verify(True, True) == 1
    assert calls == ["current", "web"]
    removed = []

    def docker(*args):
        if "inspect" in args:
            return obj.name.encode() if args[-1].endswith(":web") else b"foreign"
        removed.append(args)

    monkeypatch.setattr(recovery, "docker", docker)
    assert not obj.cleanup()
    assert removed == [("image", "rm", obj.name + ":web")]
    assert obj.report["recovery_status"] == "not_run"
    assert all(not step["ok"] for step in obj.report["steps"][-2:])


@pytest.mark.parametrize("authorized", [False, True])
def test_no_combined_or_unauthorized(tmp_path, monkeypatch, authorized):
    monkeypatch.setattr(recovery, "ROOT", tmp_path)
    with pytest.raises(ValueError):
        candidate.Candidate(tmp_path).verify(authorized, not authorized)
