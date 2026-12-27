"""Run tune first, then compare in fresh processes with a locked selection."""

import argparse
import asyncio
import json
import platform
import subprocess
import sys
from functools import partial
from hashlib import sha256
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

from ..benchmark import probes
from ..benchmark.adapter import lexical, store
from ..benchmark.dataset import CATEGORIES, PARTITIONS, digest, load, manifest
from ..benchmark.run import encode, summarize, timing
from .bm25 import candidate
from .policy import GATES, GRID, QUALITY_SHA, decision, select

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parents[4] / "docs/phase-5e2/evidence/quality.json"


def read(path):
    return json.loads(path.read_bytes())


def save(path, data):
    with path.open("xb") as f:
        f.write(encode(data).encode())


def identity():
    return dict(
        version="bm25-v1",
        lexical_sha256=QUALITY_SHA,
        grid=[p.model_dump() for p in GRID],
        gates=GATES,
        files={
            p.name: sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
            for p in sorted(HERE.glob("*.py"))
        },
    )


def reference():
    if sha256(REFERENCE.read_bytes()).hexdigest() != QUALITY_SHA:
        raise ValueError("E2 quality snapshot drift")
    return read(REFERENCE)


def peak_bytes():
    if sys.platform != "win32":
        import resource

        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
            1 if sys.platform == "darwin" else 1024
        )
    import ctypes as c

    class Memory(c.Structure):
        _fields_ = [
            ("cb", c.c_uint32),
            ("faults", c.c_uint32),
            ("peak", c.c_size_t),
            ("rest", c.c_size_t * 7),
        ]

    record = Memory()
    if not c.windll.psapi.GetProcessMemoryInfo(c.c_void_p(-1), c.byref(record), c.sizeof(record)):
        raise OSError("Process memory unavailable")
    return record.peak


async def measure(index, development):
    start = perf_counter()
    docs, cases = load()
    if development:
        cases = tuple(c for c in cases if c.query.case_id.startswith("development-"))
        selected = {s.document for c in cases for s in c.sources}
        docs = tuple(d for d in docs if d.source.document in selected)
    rank = lexical if index == -1 else partial(candidate, params=GRID[index])
    async with store(docs) as repo:
        preparation = perf_counter() - start
        warm = []
        changes = []
        errors = 0
        for turn in range(6):
            rows = {}
            samples = []
            for c in cases:
                key = c.query.case_id
                q = c.query.model_copy(update={"case_id": "blind"})
                begin = perf_counter()
                try:
                    rows[key] = await rank(repo, q)
                except Exception:
                    rows[key] = None
                    errors += 1
                samples.append(1000 * (perf_counter() - begin))
            if not turn:
                first = samples
                primary = rows
            else:
                warm.extend(samples)
                changes.extend(key for key in rows if rows[key] != primary[key])
        # Redirect only the E2 probe suite's imported adapter in this disposable process.
        with patch.object(probes, "lexical", rank):
            operational = await probes.probes(repo, cases)
    quality = dict(
        overall=summarize(cases, primary, True),
        operational=operational,
        changes=changes,
        errors=errors,
    )
    if not development:
        quality["partitions"] = {}
        for part in PARTITIONS:
            subset = [c for c in cases if c.query.case_id.startswith(part + "-")]
            quality["partitions"][part] = dict(
                summary=summarize(subset, primary, True),
                categories={
                    k: summarize([c for c in subset if c.query.case_id.split("-")[1] == k], primary)
                    for k in CATEGORIES
                },
            )
    perf = dict(
        first=timing(first),
        warm=timing(warm),
        preparation_ms=1000 * preparation,
        peak_bytes=peak_bytes(),
        errors=errors,
    )
    return quality, perf


def worker(index, folder=None):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "experiments.retrieval.comparison.run",
            "worker",
            str(index),
            *(["--freeze", str(folder)] if folder else []),
        ],
        capture_output=True,
        check=True,
        timeout=180,
    )
    return json.loads(result.stdout)


def freeze(data):
    if data["grid"] != identity()["grid"]:
        raise ValueError("Parameter grid mismatch")
    control, *variants = data["summaries"]
    index = select(control, variants)
    return dict(
        index=index,
        parameters=GRID[index].model_dump(),
        tuning_sha256=digest(data),
        identity=identity(),
    )


def tune(folder):
    folder.mkdir(exist_ok=False, parents=True)
    summaries = []
    timings = []
    for index in range(-1, len(GRID)):
        quality, perf = worker(index)
        if quality["changes"] or quality["errors"]:
            raise ValueError("Unstable development retrieval")
        summaries.append(quality["overall"])
        timings.append(perf)
    data = dict(summaries=summaries, grid=identity()["grid"])
    save(folder / "development.json", data)
    save(folder / "development-times.json", timings)
    save(folder / "freeze.json", freeze(data))


def locked(folder):
    record = read(folder / "freeze.json")
    if record != freeze(read(folder / "development.json")):
        raise ValueError("Configuration freeze mismatch")
    return record


def compare(folder):
    record = locked(folder)
    ref = reference()
    results = {}
    times = {"lexical": [], "bm25": []}
    for engine in ("lexical", "bm25", "bm25", "lexical"):
        q, t = worker(-1 if engine == "lexical" else record["index"], folder)
        if q != results.setdefault(engine, q) or q["changes"]:
            raise ValueError("Inconclusive: ranking drift")
        times[engine].append(t)
    base = results["lexical"]
    if base["partitions"] != ref["partitions"] or base["operational"] != ref["operational"]:
        raise ValueError("Inconclusive: lexical baseline drift")
    if base["errors"]:
        raise ValueError("Inconclusive: baseline error")

    def p95(key):
        return sum(t["warm"]["p95_ms"] for t in times[key]) / 2

    def peak(key):
        return max(t["peak_bytes"] for t in times[key])

    resources = dict(
        latency_ratio=p95("bm25") / p95("lexical"),
        extra_bytes=peak("bm25") - peak("lexical"),
        errors=sum(t["errors"] for t in times["bm25"]),
    )
    quality = dict(
        frozen=record, benchmark=manifest(*load()), baseline=ref["fingerprints"], engines=results
    )
    save(folder / "quality.json", quality)
    save(
        folder / "resources.json",
        dict(
            system=platform.system(),
            python=platform.python_version(),
            machine=platform.machine(),
            runs=times,
            resources=resources,
            decision=decision(base, results["bm25"], resources),
        ),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("tune", "compare", "worker"))
    parser.add_argument("target")
    parser.add_argument("--freeze", type=Path)
    args = parser.parse_args()
    if args.stage == "worker":
        index = int(args.target)
        if args.freeze and index not in (-1, locked(args.freeze)["index"]):
            raise ValueError("Candidate differs from freeze")
        print(encode(asyncio.run(measure(index, args.freeze is None))))
    elif args.stage == "tune":
        tune(Path(args.target))
    else:
        compare(Path(args.target))
