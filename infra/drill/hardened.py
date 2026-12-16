"""Evidence controller for an opt-in, signed, disposable image verification."""

import hashlib
import io
import json
import os
import re
import subprocess
import tarfile
import tempfile
from pathlib import Path
from uuid import uuid4

import run

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TOTAL = 14


def check_probe(role, raw):
    data = json.loads(raw)
    checks = {"locked", "tools_absent", "layout", "runtime", "imports"}
    if role == "api":
        checks.add("zones")
    if not isinstance(data, dict) or data.keys() != checks | {"uid", "packages"}:
        raise ValueError("unexpected probe format")
    if any(type(data[k]) is not int or data[k] <= 0 for k in ("uid", "packages")):
        raise ValueError("invalid uid or package count")
    if any(type(data[k]) is not bool for k in checks):
        raise ValueError("invalid evidence")
    return data


def check_browser(raw):
    stats = json.loads(raw)["stats"]
    if any(
        type(stats[k]) is not int
        for k in ("expected", "unexpected", "skipped", "flaky")
    ):
        raise ValueError("invalid stats")
    if [stats[k] for k in ("expected", "unexpected", "skipped", "flaky")] != [
        TOTAL,
        0,
        0,
        0,
    ]:
        raise ValueError("incomplete browser verification")
    return TOTAL


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=60)


class Audit:
    def __init__(self, folder, check):
        self.project = "classdr" + uuid4().hex
        self.file = ROOT / "logs/drill" / (self.project + "-runtime.json")
        self.file.parent.mkdir(parents=True, exist_ok=True)
        self.root = folder / "inputs"
        self.report = {
            "project": self.project,
            "mode": "check" if check else "run",
            "images": {},
            "removed_tags": [],
            "passed": False,
            "scan": "not_run",
        }
        print("Sanitized evidence", self.file, flush=True)

    def stage(self, name):
        self.report["stage"] = name
        self.save()
        print(name, flush=True)

    def save(self):
        self.file.write_text(json.dumps(self.report, indent=2), encoding="ascii")

    def prepare(self):
        self.stage("clean application and drill inputs")
        rev = git("rev-parse", "HEAD").decode().strip()
        if git(
            "status", "--porcelain", "--untracked-files=normal", "--", "apps", "infra"
        ):
            raise RuntimeError("commit inputs before verification")
        self.report["revision"] = rev
        self.stage("export committed inputs")
        tree = git("archive", rev, "apps/api", "apps/web", "infra/staging")
        with tarfile.open(fileobj=io.BytesIO(tree)) as tar:
            tar.extractall(self.root, filter="data")
        self.report["inputs_sha256"] = hashlib.sha256(tree).hexdigest()
        self.stage("match client and locked Playwright")
        self.client = Path(os.environ.get("DRILL_WEB_TESTS", run.WEB)).resolve()
        web = self.root / "apps/web"
        expected = {
            p.relative_to(web)
            for p in (web / "tests/integration").rglob("*")
            if p.is_file()
        }
        actual = {
            p.relative_to(self.client)
            for p in (self.client / "tests/integration").rglob("*")
            if p.is_file()
        }
        if expected != actual or not expected:
            raise ValueError("test tree mismatch")
        for f in [
            *expected,
            Path("package-lock.json"),
            Path("playwright.integration.config.ts"),
            Path("package.json"),
        ]:
            if (web / f).read_bytes().replace(b"\r\n", b"\n") != (
                self.client / f
            ).read_bytes().replace(b"\r\n", b"\n"):
                raise ValueError("test client mismatch")
        lock = json.loads((web / "package-lock.json").read_bytes())["packages"]
        for pkg in ("@playwright/test", "playwright", "playwright-core"):
            path = "node_modules/" + pkg
            if (
                json.loads((self.client / path / "package.json").read_bytes())[
                    "version"
                ]
                != lock[path]["version"]
            ):
                raise ValueError("Playwright version mismatch")
        self.stage("verify pinned bases")
        for role in ("api", "web"):
            recipe = (self.root / "infra/staging" / (role + ".Dockerfile")).read_text()
            refs = re.findall(r"^FROM (\S+)", recipe, re.MULTILINE)
            if len(refs) != 2 or not all(
                re.fullmatch(r"[\w./:-]+@sha256:[0-9a-f]{64}", x) for x in refs
            ):
                raise ValueError("unpinned image")
            self.report[role + "_bases"] = refs
        env = {**os.environ, "BROWSER_EXTERNAL_SERVERS": "1", "CI": "1"}
        self.stage("discover signed scenarios")
        listed = subprocess.run(
            [
                "node",
                "node_modules/playwright/cli.js",
                "test",
                "--config",
                "playwright.integration.config.ts",
                "--list",
                "--reporter=list",
            ],
            cwd=self.client,
            env=env,
            check=True,
            capture_output=True,
            timeout=90,
        )
        if not re.search(rb"Total: 14 tests in ", listed.stdout):
            raise RuntimeError("unexpected browser selection")
        self.report["discovered"] = TOTAL

    def image(self, role, identity, env):
        parts = identity.split()
        expected = "node" if role == "web" else "classroom"
        if (
            len(parts) != 2
            or not re.fullmatch("sha256:[a-f0-9]{64}", parts[0])
            or parts[1] != expected
        ):
            raise ValueError("wrong image identity")
        image = {"id": parts[0], "user": expected}
        self.report["images"][role] = image
        if role == "fixture":
            return
        self.stage("probe " + role)
        if role == "api":
            command = ["python", "-"]
            payload = (HERE / "image_api.py").read_bytes()
        else:
            command = ["node", "-e", (HERE / "image_web.cjs").read_text()]
            payload = (self.root / "apps/web/package-lock.json").read_bytes()
        result = subprocess.run(
            [
                *run.DOCKER,
                "run",
                "--rm",
                "-i",
                "--network",
                "none",
                "--read-only",
                "--cap-drop=ALL",
                "--security-opt=no-new-privileges",
                "--label",
                "classroom.drill=" + self.project,
                parts[0],
                *command,
            ],
            env=env,
            input=payload,
            capture_output=True,
            timeout=90,
            check=True,
        )
        image["checks"] = check_probe(role, result.stdout)
        self.save()
        if not all(image["checks"].values()):
            raise RuntimeError("runtime policy failed")

    def verify_running(self, compose, docker):
        self.stage("match service images")
        for service, role in (
            ("api", "fixture"),
            ("worker", "fixture"),
            ("web", "web"),
            ("migrations", "api"),
            ("checkpoint-init", "api"),
        ):
            [cid] = compose("ps", "-a", "-q", service, capture=True).split()
            actual = docker(
                "inspect", "--format", "{{.Image}}", cid, capture=True
            ).strip()
            if actual != self.report["images"][role]["id"]:
                raise ValueError("service image mismatch")
        self.report["matched_services"] = True

    def browser(self, cmd, cwd, env):
        self.stage("signed integration")
        child_env = {
            k: v for k, v in env.items() if not k.startswith("PLAYWRIGHT_JSON_")
        }
        result = subprocess.run(
            cmd, cwd=cwd, env=child_env, capture_output=True, check=False, timeout=1800
        )
        self.report["playwright_exit"] = result.returncode
        result.check_returncode()
        self.report["passed_cases"] = check_browser(result.stdout)
        self.save()


def main():
    import argparse

    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--run", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="dr-") as temp:
        folder = Path(temp)
        audit = Audit(folder, args.check)
        try:
            audit.prepare()
            audit.stage("compose config")
            run.run(folder, args.check, audit=audit)
            if not args.check:
                report = audit.report
                if not (
                    report.get("matched_services")
                    and report.get("passed_cases") == TOTAL
                    and report.get("down")
                    and sorted(report["removed_tags"]) == ["api", "fixture", "web"]
                ):
                    raise RuntimeError("incomplete execution")
            audit.report["passed"] = True
            audit.stage("controller verified" if args.check else "finished")
        except Exception as exc:  # noqa: BLE001 - never print raw subprocess output
            audit.report.update(
                error=type(exc).__name__, exit=getattr(exc, "returncode", None)
            )
            audit.save()
            print("Failed at", audit.report["stage"], type(exc).__name__)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
