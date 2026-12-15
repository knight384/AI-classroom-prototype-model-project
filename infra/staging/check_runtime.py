"""Check the actual API environment and the expected npm production dependency set."""

import json
from importlib.metadata import distributions
from pathlib import Path
from zoneinfo import ZoneInfo


def check() -> None:
    packages = {d.metadata["Name"].lower() for d in distributions()}
    if packages & {"pytest", "ruff"} or not {"tzdata", "fastapi"} <= packages:
        raise RuntimeError("Unexpected API runtime dependencies")
    for zone in ("UTC", "Asia/Calcutta", "Asia/Kolkata"):
        ZoneInfo(zone)
    root = Path(__file__).resolve().parents[2]
    lock = json.loads((root / "apps/web/package-lock.json").read_text(encoding="utf8"))
    # Optional peers may still be installed. This checks mandatory dependencies only.
    installed = {
        path.split("node_modules/")[-1]
        for path, entry in lock["packages"].items()
        if path and not entry.get("dev") and not entry.get("devOptional")
    }
    if installed & {"@playwright/test", "eslint"} or not {"next", "react"} <= installed:
        raise RuntimeError("Unexpected web runtime dependency classification")
    print("API runtime and web lock classification passed")


if __name__ == "__main__":
    check()
