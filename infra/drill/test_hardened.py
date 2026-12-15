"""Controller checks use no Docker daemon, credentials or learner records."""

import json
import subprocess

import hardened
import pytest

IMAGE = "sha256:" + "a" * 64
PROBE = {
    "uid": 1001,
    "packages": 42,
    "runtime": True,
    "locked": True,
    "tools_absent": True,
    "imports": True,
    "layout": True,
    "zones": True,
}


@pytest.mark.parametrize(
    "change",
    [
        {"uid": 0},
        {"uid": True},
        {"uid": -1},
        {"packages": 0},
        {"locked": 1},
        {"zones": "true"},
        {"log": "private"},
    ],
)
def test_probe_fails_closed(change):
    with pytest.raises(ValueError):
        hardened.check_probe("api", json.dumps(PROBE | change))


@pytest.mark.parametrize("role", ["api", "web"])
def test_probe_isolated_and_rejects_dev_tools(tmp_path, monkeypatch, role):
    monkeypatch.setattr(hardened, "ROOT", tmp_path)
    audit = hardened.Audit(tmp_path, False)
    web = audit.root / "apps/web"
    web.mkdir(parents=True)
    (web / "package-lock.json").write_text("{}")
    result = {**PROBE, "tools_absent": False}
    if role == "web":
        result.pop("zones")

    def execute(cmd, **options):
        assert IMAGE in cmd and "--read-only" in cmd and "--rm" in cmd
        assert cmd[cmd.index("--network") + 1] == "none"
        assert not set(cmd).intersection(
            {"--user", "--privileged", "--mount", "-v", "-e=SECRET"}
        )
        assert options["capture_output"] and options["timeout"] == 90
        return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps(result).encode())

    monkeypatch.setattr(subprocess, "run", execute)
    identity = IMAGE + (" node" if role == "web" else " classroom")
    with pytest.raises(RuntimeError, match="policy"):
        audit.image(role, identity, {})
    assert (
        json.loads(audit.file.read_text())["images"][role]["checks"]["tools_absent"]
        is False
    )
    result["tools_absent"] = True
    audit.image(role, identity, {})
    with pytest.raises(ValueError):
        audit.image(role, IMAGE + " root", {})


@pytest.mark.parametrize(
    "change",
    [
        {"skipped": 1},
        {"flaky": 1},
        {"unexpected": 1},
        {"expected": 13},
        {"expected": True},
    ],
)
def test_browser_counts(change):
    counts = {"expected": 14, "unexpected": 0, "skipped": 0, "flaky": 0}
    assert hardened.check_browser(json.dumps({"stats": counts})) == 14
    with pytest.raises(ValueError):
        hardened.check_browser(json.dumps({"stats": counts | change}))


def test_service_image_mismatch(tmp_path, monkeypatch):
    monkeypatch.setattr(hardened, "ROOT", tmp_path)
    audit = hardened.Audit(tmp_path, False)
    audit.report["images"] = {r: {"id": IMAGE} for r in ("api", "web", "fixture")}

    def compose(*args, **kwargs):
        return args[-1]

    def inspect(*args, **kwargs):
        return "other" if args[-1] == "worker" else IMAGE

    with pytest.raises(ValueError, match="image mismatch"):
        audit.verify_running(compose, inspect)
    assert "matched_services" not in audit.report
    audit.verify_running(compose, lambda *args, **kwargs: IMAGE)
    assert audit.report["matched_services"]
