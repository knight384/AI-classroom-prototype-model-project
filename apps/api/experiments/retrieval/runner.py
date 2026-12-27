"""Score closed-world rankings. No production services or content in reports."""

from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from hashlib import sha256
from math import fsum, log2
from statistics import fmean
from time import perf_counter

from pydantic import TypeAdapter, ValidationError

from .contracts import (
    Alias,
    Case,
    Config,
    Diagnostics,
    Metrics,
    Passage,
    Query,
    Report,
    Response,
    Result,
    Summary,
)

type Adapter = Callable[[Query], Response | None]


def synthetic(rows: Mapping[str, Response]) -> Adapter:
    snapshot = dict(rows)
    return lambda query: snapshot.get(query.case_id)


def _reason(case: Case, p: Passage, catalog: dict) -> str | None:
    source = next((s for s in case.sources if s.document == p.document), None)
    if source is None:
        return "unknown_source"
    if source.owner != case.query.owner:
        return "unauthorized"
    if source.state != "ready":
        return source.state
    if p.document not in case.query.documents:
        return "unauthorized"
    if source.revision != p.revision:
        return "stale_revision"
    if (p.document, p.chunk) not in catalog:
        return "unknown_chunk"
    if catalog[p.document, p.chunk].passage != p:
        return "ambiguous"
    return None


def _match(case: Case, response: Response) -> tuple[list[int], Diagnostics]:
    catalog = {(j.passage.document, j.passage.chunk): j for j in case.judgments}
    counts = Counter()
    seen = set()
    grades = []
    for hit in sorted(
        response.hits,
        key=lambda h: (
            -h.score,
            h.passage.document,
            h.passage.revision,
            h.passage.page,
            h.passage.offset,
            h.passage.chunk,
            h.passage.length,
        ),
    ):
        p = hit.passage
        reason = _reason(case, p, catalog)
        if reason:
            counts[reason] += 1
            counts["invalid_sources"] += 1
            grades.append(0)
            continue
        judgment = catalog[p.document, p.chunk]
        if judgment.group in seen:
            counts["duplicates"] += 1
            grades.append(0)
        else:
            seen.add(judgment.group)
            grades.append(judgment.grade)
    return grades, Diagnostics(returned=len(grades), **counts)


def _metrics(k: int, grades: list[int], pool: list[int], binary: bool) -> Metrics:
    def dcg(values: list[int]) -> float:
        return fsum(
            (1 if binary and g else 2**g - 1) / log2(rank + 1)
            for rank, g in enumerate(values[:k], 1)
        )

    ranks = [i for i, g in enumerate(grades[:k], 1) if g]
    gain = dcg(grades)
    return Metrics(
        k=k,
        precision=len(ranks) / k,
        recall=len(ranks) / len(pool),
        reciprocal_rank=1 / ranks[0] if ranks else 0,
        hit=float(bool(ranks)),
        dcg=gain,
        ndcg=gain / dcg(pool),
        average_precision=fsum(i / rank for i, rank in enumerate(ranks, 1)) / min(k, len(pool)),
    )


def _evaluate(case: Case, adapter: Adapter, config: Config) -> Result:
    diagnostics = Diagnostics()
    grades = []
    try:
        response = adapter(case.query)
        if response is not None:
            response = Response.model_validate(response)
    except TimeoutError:
        outcome = "timeout"
    except ValidationError:
        outcome = "invalid"
    except Exception:
        # An adapter failure must cost a query. Never echo exception payloads.
        outcome = "error"
    else:
        if response is None:
            outcome = "missing"
        elif response.denied:
            outcome = "denied" if case.expected == "deny" else "unexpected_denial"
        else:
            grades, diagnostics = _match(case, response)
            if diagnostics.invalid_sources:
                outcome = "invalid"
                grades = []
            elif case.expected == "deny":
                outcome = "expected_denial"
            else:
                outcome = "ranked" if grades else "empty"
    pool = sorted({j.group: j.grade for j in case.judgments if j.grade}.values(), reverse=True)
    return Result(
        case_id=case.query.case_id,
        outcome=outcome,
        diagnostics=diagnostics,
        metrics=tuple(
            _metrics(k, grades, pool, config.relevance == "binary") for k in config.cutoffs
        )
        if pool
        else (),
        passed_policy=None
        if pool
        else outcome == ("denied" if case.expected == "deny" else "empty"),
    )


DEFAULT_CONFIG = Config()


def evaluate(
    cases: Iterable[Case],
    adapter: Adapter,
    *,
    adapter_id: str,
    config: Config = DEFAULT_CONFIG,
    timings: list[float] | None = None,
) -> Report:
    """Append optional per-case elapsed seconds separately, in case ID order."""
    name = TypeAdapter(Alias).validate_python(adapter_id, strict=True)
    config = Config.model_validate(config)
    ordered = sorted((Case.model_validate(c) for c in cases), key=lambda c: c.query.case_id)
    count = len(ordered)
    if not count or len({c.query.case_id for c in ordered}) != count:
        raise ValueError("A nonempty suite with unique case IDs is required")
    digest = sha256(TypeAdapter(list[Case]).dump_json(ordered)).hexdigest()
    rows = []
    for case in ordered:
        start = perf_counter()
        rows.append(_evaluate(case, adapter, config))
        if timings is not None:
            timings.append(perf_counter() - start)
    totals = Diagnostics(
        **{
            key: sum(getattr(row.diagnostics, key) for row in rows)
            for key in Diagnostics.model_fields
        }
    )
    scored = [row.metrics for row in rows if row.metrics]
    macro = tuple(
        Metrics(
            k=column[0].k,
            **{
                field: fmean(getattr(m, field) for m in column)
                for field in Metrics.model_fields
                if field != "k"
            },
        )
        for column in zip(*scored, strict=True)
    )

    def accuracy(expected: str) -> float | None:
        values = [
            int(bool(row.passed_policy))
            for case, row in zip(ordered, rows, strict=True)
            if case.expected == expected
        ]
        return fmean(values) if values else None

    summary = Summary(
        cases=count,
        answerable=len(scored),
        failures=sum(row.outcome not in ("empty", "ranked", "denied") for row in rows),
        empty_rate=sum(row.outcome == "empty" for row in rows) / count,
        duplicate_rate=totals.duplicates / totals.returned if totals.returned else None,
        diagnostics=totals,
        macro=macro,
        denial_accuracy=accuracy("deny"),
        abstention_accuracy=accuracy("abstain"),
    )
    return Report(
        adapter=name, dataset_sha256=digest, config=config, results=tuple(rows), summary=summary
    )
