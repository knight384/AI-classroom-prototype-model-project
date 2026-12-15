"""One-shot API image probe. Run as the image user without mounts or network."""

import json
import os
import re
import shutil
import sys
import tomllib
import zoneinfo
from datetime import datetime
from importlib import metadata
from pathlib import Path


def normalized(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def inspect_api(root):
    project = tomllib.loads((root / "pyproject.toml").read_text())
    lock = tomllib.loads((root / "uv.lock").read_text())
    versions = {
        normalized(d.metadata["Name"]): d.version for d in metadata.distributions()
    }
    locked = {(normalized(p["name"]), p["version"]) for p in lock["package"]}
    direct = {
        normalized(re.split(r"[<>=!~ ;\[]", dep)[0])
        for dep in project["project"]["dependencies"]
    }
    tools = {"pytest", "ruff", "pytest-cov", "mypy", "ipython", "coverage", "debugpy"}
    stamp = datetime(2026, 12, 14, 12)

    def offsets():
        return {
            name: int(zoneinfo.ZoneInfo.no_cache(name).utcoffset(stamp).total_seconds())
            for name in ("Asia/Calcutta", "Asia/Kolkata", "UTC")
        }

    normal = offsets()
    zoneinfo.reset_tzpath(())
    expected = {"Asia/Calcutta": 19800, "Asia/Kolkata": 19800, "UTC": 0}
    import classroom.http.main
    import classroom.worker

    return {
        "runtime": sys.version_info[:2] == (3, 12)
        and os.environ.get("UV_NO_DEV") == "1",
        "locked": direct <= versions.keys() and set(versions.items()) <= locked,
        "tools_absent": not (tools & versions.keys())
        and not any(shutil.which(t) for t in tools),
        "layout": all(
            (root / f).exists() for f in ("alembic.ini", "migrations", "classroom")
        )
        and not any(
            (root / f).exists() for f in ("tests", "experiments", ".env", ".git")
        ),
        "imports": callable(classroom.http.main.app)
        and callable(classroom.worker.Worker),
        "zones": normal == expected and offsets() == expected,
        "uid": os.geteuid(),
        "packages": len(versions),
    }


if __name__ == "__main__":
    print(json.dumps(inspect_api(Path.cwd())))
