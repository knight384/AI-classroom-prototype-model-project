"""Inventory public lock entries and query OSV without sending local package names."""

import json
import tomllib
import urllib.request
from datetime import UTC, datetime
from importlib import metadata
from pathlib import Path
from urllib.parse import quote

root = Path(__file__).resolve().parents[1]
out = root / "docs/evidence"
packages = tomllib.loads((root / "apps/api/uv.lock").read_text("utf8"))["package"]
web = json.loads((root / "apps/web/package-lock.json").read_text("utf8"))["packages"]
components = {}
queries = []


def add(kind, name, version, license_name):
    ref = f"pkg:{kind}/{quote(name, safe='/')}@{version}"
    component = {"type": "library", "name": name, "version": version, "purl": ref}
    if license_name:
        component["licenses"] = [{"license": {"name": license_name}}]
    components[ref] = component


for package in packages:
    if "registry" not in package["source"]:
        continue
    name, version = package["name"], package["version"]
    try:
        dist = metadata.distribution(name)
        info = dist.metadata if dist.version == version else {}
    except metadata.PackageNotFoundError:
        info = {}
    label = info.get("License-Expression") or info.get("License", "")
    if not label or len(label) >= 120:
        # Optional platform wheels may be absent from this workstation.
        with urllib.request.urlopen(
            f"https://pypi.org/pypi/{name}/{version}/json", timeout=20
        ) as response:
            release = json.load(response)["info"]
        if release["version"] != version:
            raise ValueError("License lookup returned a different version")
        classifiers = [
            c.split(" :: ")[-1]
            for c in release["classifiers"]
            if c.startswith("License :: OSI Approved :: ")
        ]
        label = release.get("license_expression") or " / ".join(classifiers)
    add("pypi", name, version, label)
    queries.append({"package": {"ecosystem": "PyPI", "name": name}, "version": version})

for path, item in web.items():
    if path:
        add(
            "npm",
            item.get("name", path.split("node_modules/")[-1]),
            item["version"],
            item.get("license"),
        )

bom = {
    "bomFormat": "CycloneDX",
    "specVersion": "1.5",
    "version": 1,
    "components": list(components.values()),
}
(out / "locked.cdx.json").write_text(json.dumps(bom, indent=2) + "\n", encoding="utf8")
print(
    "Components",
    len(components),
    "missing license",
    sum("licenses" not in c for c in components.values()),
)
request = urllib.request.Request(
    "https://api.osv.dev/v1/querybatch",
    data=json.dumps({"queries": queries}).encode(),
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(request, timeout=25) as response:
    rows = json.load(response)["results"]
findings = {
    q["package"]["name"]: [v["id"] for v in r.get("vulns", [])]
    for q, r in zip(queries, rows, strict=True)
    if r.get("vulns")
}
evidence = {
    "checked": datetime.now(UTC).isoformat(),
    "scanned": len(rows),
    "findings": findings,
}
for name in ("orjson", "langgraph-checkpoint-postgres", "langgraph-sdk", "langsmith"):
    with urllib.request.urlopen(
        f"https://pypi.org/pypi/{name}/json", timeout=20
    ) as response:
        info = json.load(response)["info"]
    evidence[name] = [
        info["version"],
        [r for r in info["requires_dist"] or [] if "orjson" in r],
    ]
print(evidence)
for number in range(4403, 4407):
    key = f"PYSEC-2026-{number}"
    with urllib.request.urlopen(
        "https://api.osv.dev/v1/vulns/" + key, timeout=20
    ) as response:
        record = json.load(response)
    evidence[key] = [
        record["summary"],
        record.get("severity"),
        record.get("database_specific"),
        [a.get("ranges") or a.get("versions") for a in record["affected"]],
    ]
(out / "python-audit.json").write_text(
    json.dumps(evidence, indent=2) + "\n", encoding="utf8"
)
raise SystemExit(bool(findings))
