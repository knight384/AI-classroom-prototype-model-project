"""Generate deterministic E2 evidence separately from workstation timings."""

import asyncio
import json
import platform
from collections import Counter
from hashlib import sha256
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter

from classroom import study_retrieval

from ..contracts import Case, Response
from ..runner import evaluate
from .adapter import lexical, store
from .dataset import CATEGORIES, PARTITIONS, ROOT, load, manifest
from .probes import probes


def summarize(cases, rows, details=False):
    report = evaluate(cases, lambda q: rows[q.case_id], adapter_id="lexical-v1")
    output = report.summary.model_dump()
    for metric in output["macro"]:
        k = metric["k"]
        counts = []
        for c in cases:
            if c.expected == "answer":
                groups = {j.group for j in c.judgments if j.grade}
                row = next(r for r in report.results if r.case_id == c.query.case_id)
                score = next(m for m in row.metrics if m.k == k)
                counts.append((round(score.recall * len(groups)), len(groups)))
        total = sum(n for _, n in counts)
        found = sum(x for x, _ in counts)
        metric.update(
            groups=total,
            covered=found,
            micro=found / total,
            complete=sum(x == n for x, n in counts),
        )
    if details:
        output["queries"] = [
            {
                **r.model_dump(),
                "ranking": [h.passage.chunk for h in rows[r.case_id].hits]
                if isinstance(rows[r.case_id], Response)
                else [],
            }
            for r in report.results
        ]
    return output


def timing(values):
    return dict(
        calls=len(values),
        median_ms=median(values),
        p95_ms=sorted(values)[ceil(0.95 * len(values)) - 1],
        max_ms=max(values),
        qps=1000 * len(values) / sum(values),
    )


async def collect(repo, cases: tuple[Case, ...]):
    rows = {}
    times = []
    for case in cases:
        q = case.query
        start = perf_counter()
        try:
            rows[q.case_id] = await lexical(repo, q.model_copy(update={"case_id": "blind"}))
        except Exception:
            rows[q.case_id] = None
        times.append(1000 * (perf_counter() - start))
    return rows, times


async def benchmark():
    start = perf_counter()
    docs, cases = load()
    async with store(docs) as repo:
        preparation = perf_counter() - start
        primary, cold = await collect(repo, cases)
        checks = await probes(repo, cases)
        warm = []
        changes = []
        failures = []
        for _ in range(5):
            rows, samples = await collect(repo, cases)
            warm.extend(samples)
            changes.append([key for key in rows if rows[key] != primary[key]])
            failures.append(sum(v is None for v in rows.values()))
    result = manifest(docs, cases)
    api = ROOT.parents[2]
    result.update(
        engine="classroom.study_retrieval.retrieve",
        baseline="d38d076d48da33752821a6b4f72f819fc12aaacb",
        fingerprints={
            p.name: sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
            for p in [
                Path(study_retrieval.__file__),
                ROOT.parent / "runner.py",
                ROOT / "adapter.py",
                api / "uv.lock",
            ]
        },
        documents=len(docs),
        pages=sum(len(d.pages) for d in docs),
        ready_pages=sum(len(d.pages) for d in docs if d.source.state == "ready"),
        utf8_bytes=sum(len(p.encode()) for d in docs for p in d.pages),
        metric_mode="graded",
        limits="Synthetic extracted pages, no independent human review",
        overall=summarize(cases, primary),
        operational=checks,
        changed_rows=changes,
        repeat_errors=failures,
        partitions={},
    )
    for partition in PARTITIONS:
        subset = [c for c in cases if c.query.case_id.startswith(partition + "-")]
        result["partitions"][partition] = dict(
            summary=summarize(subset, primary, True),
            categories={
                key: summarize([c for c in subset if c.query.case_id.split("-")[1] == key], primary)
                for key in CATEGORIES
            },
        )
    perf = dict(
        os=platform.system(),
        release=platform.release(),
        cpu=platform.machine(),
        python=platform.python_version(),
        preparation_ms=1000 * preparation,
        first=timing(cold),
        warm=timing(warm),
        first_errors=sum(v is None for v in primary.values()),
        repeat_errors=failures,
        concurrency=1,
    )
    return result, perf


def encode(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("destination", type=Path)
    dest = parser.parse_args().destination
    dest.mkdir(parents=True, exist_ok=False)
    report, performance = asyncio.run(benchmark())
    for name, data in [("quality", report), ("performance", performance)]:
        (dest / f"{name}.json").write_bytes(encode(data).encode())
    if (
        report["overall"]["denial_accuracy"] != 1
        or any(report["repeat_errors"])
        or report["overall"]["failures"]
        or any(report["changed_rows"])
        or not all(report["operational"]["checks"].values())
        or Counter(report["operational"]["injected"].values())
        != {"timeout": 3, "invalid": 3, "missing": 3, "error": 3}
    ):
        raise SystemExit("Inspect E2 diagnostics")
