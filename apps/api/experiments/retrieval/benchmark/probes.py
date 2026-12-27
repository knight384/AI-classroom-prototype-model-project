"""Fault injection outside the frozen quality sample."""

from uuid import UUID

from ..contracts import Case, Query, Response
from ..runner import evaluate
from .adapter import lexical


def faults(cases: tuple[Case, ...]) -> dict:
    def fail(q):
        kind = q.case_id.split("-")[1]
        if kind == "fact":
            raise TimeoutError
        if kind == "formula":
            return {"hits": "invalid"}
        if kind == "calculation":
            return None
        raise RuntimeError("Injected unavailable adapter")

    selected = tuple(
        c
        for c in cases
        if c.query.case_id.split("-")[1] in ("fact", "formula", "calculation", "concept")
    )[:12]
    report = evaluate(selected, fail, adapter_id="faults")
    return {r.case_id: r.outcome for r in report.results}


async def probes(repo, cases) -> dict:
    base = cases[0]
    q = base.query
    main, note, removed, private = base.sources
    checks = {}
    for key, scope in {
        "foreign": (private.document,),
        "mixed": (main.document, private.document),
        "unknown": ("0" * 32,),
        "withdrawn": (removed.document,),
        "empty": (),
    }.items():
        request = Query(case_id=key, owner=q.owner, question=q.question, documents=scope)
        response = await lexical(repo, request)
        checks[key] = not response.hits and response.denied == bool(scope)
    rows = await repo.source_pages(UUID(q.owner), tuple(UUID(s.document) for s in base.sources))
    checks["repository_filter"] = {key.hex for key, _, _ in rows} == {main.document, note.document}
    try:
        await lexical(repo, q.model_copy(update={"documents": ("malformed",)}))
    except ValueError:
        checks["malformed_id"] = True
    else:
        checks["malformed_id"] = False

    gold = base.judgments[0].passage

    def diagnose(*anchors):
        def response(_):
            return Response.model_validate(
                {"hits": tuple({"passage": p, "score": -i} for i, p in enumerate(anchors))}
            )

        return evaluate([base], response, adapter_id="probe").results[0]

    for field, update in {
        "stale_revision": {"revision": "old"},
        "ambiguous": {"offset": 1},
        "unknown_chunk": {"chunk": "absent"},
    }.items():
        result = diagnose(gold.model_copy(update=update))
        checks[field] = result.outcome == "invalid" and getattr(result.diagnostics, field) == 1
    duplicate = diagnose(gold, gold)
    checks["duplicate"] = (
        duplicate.diagnostics.duplicates == 1 and duplicate.metrics[1].precision == 1 / 3
    )
    checks["malformed_response"] = diagnose(None).outcome == "invalid"
    return {"checks": checks, "injected": faults(cases)}
