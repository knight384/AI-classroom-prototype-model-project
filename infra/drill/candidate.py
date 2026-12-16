"""Pinned PR 29 rehearsal. Reuse the candidate API for inspection and recovery."""

import argparse
import hashlib
import io
import json
import re
import subprocess
import tarfile
import tempfile
from pathlib import Path
from time import perf_counter
from typing import ClassVar

import recovery
from hardened import check_probe
from scout_report import preflight, scan, token

ROOT = recovery.ROOT
HERE = recovery.HERE
CURRENT = "afb1fb2bbdf010e4fdee5693f234760c03be066c"
INPUT = "b56919b3c080c6d187aee7ad9015903ec5896f8bf3cd20c1cfd3540ce7d1bd1f"


def sources(folder):
    raw = subprocess.check_output(
        ["git", "archive", CURRENT, "apps/api", "apps/web", "infra/staging"],
        cwd=ROOT,
        timeout=90,
    )
    if hashlib.sha256(raw).hexdigest() != INPUT:
        raise ValueError("archive hash changed")
    with tarfile.open(fileobj=io.BytesIO(raw)) as tree:
        tree.extractall(folder, filter="data")
    baseline = json.loads((ROOT / "docs/evidence/phase4-hardened.json").read_text())
    if baseline["revision"] != CURRENT or baseline["inputs_sha256"] != INPUT:
        raise ValueError("unexpected baseline")
    for role in ("api", "web"):
        recipe = (folder / "infra/staging" / (role + ".Dockerfile")).read_text()
        if (
            re.findall(r"^FROM (\S+)", recipe, re.MULTILINE)
            != baseline[role + "_bases"]
        ):
            raise ValueError("base changed")
    return baseline


def packages(role, identity):
    if role == "web":
        command = [
            "node",
            "-e",
            """
const fs=require('fs'), path=require('path'), rows={};
function walk(d){
 for(const n of fs.readdirSync(d)){
  if(n.startsWith('.')) continue;
  const sub=path.join(d,n);
  if(n.startsWith('@')){walk(sub);continue;}
  const p=JSON.parse(fs.readFileSync(sub+'/package.json'));
  rows[sub]=p.version;
  if(fs.existsSync(sub+'/node_modules'))walk(sub+'/node_modules');
 }
}
walk('node_modules');console.log(JSON.stringify(rows))
""",
        ]
    else:
        command = [
            "python",
            "-c",
            "import json,importlib.metadata as m; print(json.dumps({d.name:d.version for d in m.distributions()}))",
        ]
    raw = probe(identity, command)
    return {token(k): token(v) for k, v in json.loads(raw).items()}


def probe(identity, command, payload=b""):
    return recovery.docker(
        "run",
        "--rm",
        "-i",
        "--read-only",
        "--network",
        "none",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        identity,
        *command,
        payload=payload,
    )


class IncompleteScan(RuntimeError):
    """Mark the timed stage failed while retaining the adapter diagnostics."""


class Candidate(recovery.Drill):
    revisions: ClassVar[dict[str, str]] = {
        "current": CURRENT,
        "prior": recovery.REVISIONS["current"],
    }

    def __init__(self, folder):
        super().__init__(folder)
        self.data["candidate"] = True
        self.file = self.file.with_name(self.name + "-candidate.json")
        self.report.update(scan={}, candidate=CURRENT, inputs_sha256=INPUT)
        self.inputs = folder / "verified"

    def build(self, role, rev):
        if role == "prior":
            return super().build(role, rev)
        if rev != CURRENT or role not in {"current", "web"}:
            raise ValueError("unknown build")
        name = "api" if role == "current" else "web"
        if name == "api" and self.report.get("mode") != "scan_only":
            recovery.probe_files(self.folder / "probe", self.inputs / "apps/api")
        tag = self.name + ":" + role
        self.resources.append(("image", tag))
        recipe = (self.inputs / "infra/staging" / (name + ".Dockerfile")).read_bytes()
        start = perf_counter()
        recovery.docker(
            "build",
            "--platform",
            "linux/amd64",
            "--label",
            self.label,
            "-t",
            tag,
            "-f",
            "-",
            self.inputs / "apps" / name,
            payload=recipe,
            timeout=2400,
        )
        elapsed = round(perf_counter() - start, 3)
        identity, user, arch, label = (
            recovery.docker(
                "image",
                "inspect",
                "--format",
                '{{.Id}} {{.Config.User}} {{.Os}}/{{.Architecture}} {{index .Config.Labels "classroom.drill"}}',
                tag,
            )
            .decode()
            .split()
        )
        old = self.baseline["images"][name]
        if (
            label != self.name
            or not re.fullmatch("sha256:[a-f0-9]{64}", identity)
            or user != old["user"]
            or arch != "linux/amd64"
        ):
            raise ValueError("unexpected image")
        entry = {
            "id": identity,
            "revision": rev,
            "previous": old["id"],
            "same_id": identity == old["id"],
            "user": user,
            "platform": arch,
            "build_seconds": elapsed,
            "bases": self.baseline[name + "_bases"],
            "previous_checks": old["checks"],
        }
        self.report["images"][role] = entry
        if name == "api":
            raw = probe(identity, ["python", "-"], (HERE / "image_api.py").read_bytes())
        else:
            raw = probe(
                identity,
                ["node", "-e", (HERE / "image_web.cjs").read_text()],
                (self.inputs / "apps/web/package-lock.json").read_bytes(),
            )
        entry["checks"] = check_probe(name, raw)
        if not all(entry["checks"].values()):
            raise ValueError("runtime policy failed")
        entry["inventory"] = packages(name, identity)
        if len(entry["inventory"]) != entry["checks"]["packages"]:
            raise ValueError("inventory count mismatch")
        entry["checks_match"] = entry["checks"] == old["checks"]
        if role == "web":
            native = json.loads(
                (ROOT / "docs/evidence/phase4-native-web.json").read_bytes()
            )
            installed = entry["inventory"]
            entry["native_only"] = sorted(native.keys() - installed.keys())
            entry["linux_only"] = sorted(installed.keys() - native.keys())
            entry["changed_versions"] = sorted(
                k for k in native.keys() & installed.keys() if native[k] != installed[k]
            )

    def verify(self, authorized, scan_only):
        if authorized != scan_only:
            raise ValueError("Scout requires authorized scan-only mode")
        self.report.update(
            mode="scan_only" if scan_only else "recovery", recovery_status="not_run"
        )
        if scan_only:
            self.file = self.file.with_name(self.name + "-scan.json")
            with self.step("Scout CLI and parser preflight"):
                self.report["scanner"] = preflight()
        with self.step("verify archived inputs"):
            self.baseline = sources(self.inputs)
        if scan_only:
            with self.step("build current"):
                self.build("current", CURRENT)
        else:
            self.report["recovery_status"] = "incomplete"
            self.execute()
            self.report["recovery_status"] = "verified"
            self.report["recovery_verified"] = True
        with self.step("build web"):
            self.build("web", CURRENT)
        if not authorized:
            self.report["scan"] = {"status": "not_authorized"}
            return 0
        code = 0
        for role in ("current", "web"):
            try:
                with self.step("scout " + role):
                    result = scan(self.report["images"][role]["id"])
                    self.report["scan"][role] = result
                    if result["status"] == "incomplete":
                        code = 1
                        raise IncompleteScan("incomplete scan")
                    if result["exit"] and not code:
                        code = 2
            except IncompleteScan:
                continue
            except (
                OSError,
                ValueError,
                KeyError,
                TypeError,
                IndexError,
                subprocess.SubprocessError,
            ) as exc:
                self.report["scan"][role] = {
                    "status": "incomplete",
                    "error": type(exc).__name__,
                }
                code = 1
        return code


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--run", action="store_true")
    mode.add_argument("--scan-only", action="store_true")
    parser.add_argument(
        "--authorized-scout",
        action="store_true",
        help="Owner approved external metadata processing with existing no-extra-cost access",
    )
    args = parser.parse_args()
    if args.scan_only != args.authorized_scout:
        parser.error("use --scan-only with --authorized-scout, or --run alone")
    with tempfile.TemporaryDirectory(prefix="cd-") as folder:
        drill = Candidate(Path(folder))
        if args.scan_only:
            drill.file = drill.file.with_name(drill.name + "-scan.json")
        print(drill.file, flush=True)
        code = 1
        try:
            code = drill.verify(args.authorized_scout, args.scan_only)
        except Exception as exc:  # noqa: BLE001 - no raw process logs or environment data
            drill.report["failure"] = type(exc).__name__
        finally:
            start = perf_counter()
            drill.report["cleanup_ok"] = drill.cleanup()
            if not drill.report["cleanup_ok"]:
                code = 1
            drill.report["cleanup_seconds"] = round(perf_counter() - start, 3)
            drill.report.update(exit=code, passed=code == 0)
            drill.save()
        print("Candidate exit", code, "Scan requested", args.authorized_scout)
        return code


if __name__ == "__main__":
    raise SystemExit(main())
