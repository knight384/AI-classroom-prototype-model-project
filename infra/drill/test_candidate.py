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
    calls = []
    monkeypatch.setattr(candidate, "sources", lambda folder: {})

    def build(role, rev):
        assert rev == candidate.CURRENT
        obj.report["images"][role] = {"id": role}

    monkeypatch.setattr(obj, "build", build)
    monkeypatch.setattr(obj, "execute", lambda: build("current", candidate.CURRENT))

    def scan(image):
        calls.append(image)
        return {"exit": 2 if image == "current" else 0}

    monkeypatch.setattr(candidate, "scan", scan)
    assert obj.verify(enabled, False) == (2 if enabled else 0)
    assert calls == (["current", "web"] if enabled else [])
    assert obj.report["recovery_verified"]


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
