"""One local Scout invocation per inspected image. Persist only allowlisted fields."""

import json
import re
import subprocess
import tempfile
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from recovery import DOCKER

LIMIT = 32 * 1024 * 1024


def token(value):
    if not isinstance(value, str) or not re.fullmatch(
        r"[@a-zA-Z0-9._:+/~^-]{1,180}", value
    ):
        raise ValueError("metadata")
    return value


class UnsupportedReport(ValueError):
    """The output lacks the expected GitLab vulnerability collection."""


def parse(payload: bytes | str, code: int) -> dict:
    data = json.loads(payload)
    if not isinstance(data, dict) or not isinstance(data.get("vulnerabilities"), list):
        raise UnsupportedReport("schema")
    meta = data.get("scan", {})
    if not isinstance(meta, dict) or meta.get("status", "success") != "success":
        raise ValueError("analysis_status")
    rows = data["vulnerabilities"]
    if (
        data.get("errors")
        or data.get("error")
        or (not rows and meta.get("status") != "success")
    ):
        raise ValueError("analysis_status")
    if code != (2 if rows else 0):
        raise ValueError("exit_mismatch")
    results = []
    for row in rows:
        dep = row["location"]["dependency"]
        package = dep["package"]
        severity = row["severity"].lower()
        if severity not in {
            "critical",
            "high",
            "medium",
            "low",
            "info",
            "unknown",
            "negligible",
            "unspecified",
        }:
            raise ValueError("severity")
        fix = row.get("solution") or ""
        identifiers = row.get("identifiers") or []
        identifier = identifiers[0]["value"] if identifiers else row["id"]
        results.append(
            {
                "package": token(
                    package["name"] if isinstance(package, dict) else package
                ),
                "installed": token(dep["version"]),
                "severity": severity,
                "id": token(identifier),
                "solution_versions": re.findall(
                    r"(?<![\w.])\d+\.\d+[A-Za-z0-9.+:~-]{0,80}", fix
                )[:12],
                "solution_supplied": bool(fix),
            }
        )
    return {
        "counts": dict(Counter(item["severity"] for item in results)),
        "records": results,
        "exit": code,
        "feed_date": None,
    }


def preflight() -> str:
    def invoke(*args):
        proc = subprocess.run(
            [*DOCKER, "scout", *args],
            capture_output=True,
            check=True,
            stdin=subprocess.DEVNULL,
            timeout=60,
        )
        return (proc.stdout + proc.stderr).decode(errors="replace")

    version = re.search(r"version:\s*(v[0-9.]+)", invoke("version"))
    help_text = invoke("cves", "--help")
    if not version or not all(
        word in help_text
        for word in ("local://", "gitlab", "--exit-code", "--output", "--format")
    ):
        raise ValueError("unsupported Scout CLI")
    parse(b'{"scan":{"status":"success"},"vulnerabilities":[]}', 0)
    return version[1]


def signal(raw: bytes) -> str | None:
    for category, pattern in (
        (
            "authentication",
            rb"unauthorized|not logged in|authentication required|please log ?in|sign in|401 unauthorized",
        ),
        ("access_denied", rb"forbidden|permission denied|access denied"),
        (
            "arguments",
            rb"unknown flag|invalid argument|unknown shorthand|requires .*argument|invalid reference format",
        ),
        (
            "connectivity",
            rb"dial tcp|no such host|tls handshake|connection refused|network is unreachable|i/o timeout|context deadline exceeded|x509:",
        ),
        ("image_lookup", rb"no such image|image not found|cannot find image"),
        ("service_limit", rb"too many requests|rate limit"),
    ):
        if re.search(pattern, raw, re.IGNORECASE):
            return category
    return None


def scan(image: str) -> dict:
    if not re.fullmatch("sha256:[a-f0-9]{64}", image):
        raise ValueError("local ID required")
    result = {
        "status": "incomplete",
        "image": image,
        "checked": datetime.now(UTC).isoformat(),
        "format": "gitlab",
        "timeout_seconds": 600,
        "exit": None,
    }
    with tempfile.TemporaryDirectory(prefix="scout-") as root:
        path = Path(root) / "report.json"
        # File handles avoid waiting indefinitely for inherited plugin pipes on Windows.
        with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
            try:
                proc = subprocess.run(
                    [
                        *DOCKER,
                        "scout",
                        "cves",
                        "--format",
                        "gitlab",
                        "--exit-code",
                        "--output",
                        str(path),
                        "local://" + image,
                    ],
                    stdin=subprocess.DEVNULL,
                    stdout=stdout,
                    stderr=stderr,
                    timeout=600,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                return dict(result, error="scanner_timeout")
            result["exit"] = proc.returncode
            for name, stream in (("stdout", stdout), ("stderr", stderr)):
                size = stream.seek(0, 2)
                result[name + "_bytes"] = size
                stream.seek(max(0, size - 16384))
                hint = signal(stream.read(16384))
                if hint:
                    result[name + "_signal"] = hint
            size = path.stat().st_size if path.is_file() else 0
            result["report_bytes"] = size
            hint = result.get("stderr_signal") or result.get("stdout_signal")
            if proc.returncode not in (0, 2):
                return dict(result, error=hint or "scanner_exit")
            if not size:
                return dict(result, error=hint or "empty_report")
            if size > LIMIT:
                return dict(result, error="report_too_large")
            try:
                parsed = parse(path.read_bytes(), proc.returncode)
            except (json.JSONDecodeError, UnicodeDecodeError, RecursionError):
                return dict(result, error="invalid_json")
            except ValueError as exc:
                reason = str(exc)
                return dict(
                    result,
                    error=reason
                    if reason
                    in {
                        "schema",
                        "analysis_status",
                        "exit_mismatch",
                        "severity",
                        "metadata",
                    }
                    else "parser_failure",
                )
            except (AttributeError, TypeError, KeyError, IndexError):
                return dict(result, error="parser_failure")
            return {
                **result,
                **parsed,
                "status": "findings" if proc.returncode else "complete",
            }
