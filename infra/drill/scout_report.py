"""Optional Docker Scout adapter. No sign-in, repository activation or image push."""

import json
import re
import subprocess
from collections import Counter
from datetime import UTC, datetime

from recovery import DOCKER, docker


def token(value):
    if not isinstance(value, str) or not re.fullmatch(
        r"[@a-zA-Z0-9._:+/~^-]{1,180}", value
    ):
        raise ValueError("invalid package metadata")
    return value


def parse(payload, code):
    data = json.loads(payload)
    if data.get("scan", {}).get("status", "success") != "success":
        raise ValueError("incomplete analysis")
    rows = data["vulnerabilities"]
    if not isinstance(rows, list) or code != (2 if rows else 0):
        raise ValueError("inconsistent scan status")
    results = []
    for row in rows:
        dep = row["location"]["dependency"]
        severity = row["severity"].lower()
        if severity not in {
            "critical",
            "high",
            "medium",
            "low",
            "info",
            "unknown",
            "negligible",
        }:
            raise ValueError("unknown severity classification")
        fix = row.get("solution") or ""
        versions = re.findall(r"(?<![\w.])\d+\.\d+[A-Za-z0-9.+:~-]*", fix)
        results.append(
            {
                "package": token(dep["package"]["name"]),
                "installed": token(dep["version"]),
                "severity": severity,
                "id": token(row["identifiers"][0]["value"]),
                "solution_versions": versions,
                "solution_supplied": bool(fix),
            }
        )
    return {
        "counts": dict(Counter(item["severity"] for item in results)),
        "records": results,
        "exit": code,
        "feed_date": None,
    }


def scan(image):
    if not re.fullmatch("sha256:[a-f0-9]{64}", image):
        raise ValueError("local ID required")
    proc = subprocess.run(
        [*DOCKER, "scout", "version"], capture_output=True, check=True, timeout=60
    )
    version = (proc.stdout + proc.stderr).decode(errors="replace")
    match = re.search(r"version:\s*(v[0-9.]+)", version)
    if not match:
        raise ValueError("no scanner version")
    try:
        raw = docker(
            "scout",
            "cves",
            "--format",
            "gitlab",
            "--exit-code",
            "local://" + image,
            timeout=600,
        )
        code = 0
    except subprocess.CalledProcessError as exc:
        if exc.returncode != 2:
            raise
        raw, code = exc.stdout, 2
    return {
        "scanner": match[1],
        "checked": datetime.now(UTC).isoformat(),
        "image": image,
        **parse(raw, code),
    }
