"""Predeclared development selection and independent held-out gates."""

from .bm25 import Parameters

GRID = tuple(Parameters(k1=k, b=b) for k, b in [(1.2, 0.75), (0.8, 0.75), (1.6, 0.75), (1.2, 0.0)])
QUALITY_SHA = "8ac85f92abf3504347704dc22c53f352d45d793da84492292d91129c371f39a2"
GATES = dict(
    recall_gain=0.05,
    mrr_gain=0.0,
    latency_ratio=1.25,
    extra_bytes=32 * 1024**2,
    authorization_regressions=0,
    abstention_regressions=0,
    new_failures=0,
)


def at_three(summary):
    return next(m for m in summary["macro"] if m["k"] == 3)


def regressions(control, trial):
    def outcomes(summary):
        return {
            r["case_id"]: r["passed_policy"]
            for r in summary["queries"]
            if r["passed_policy"] is not None
        }

    a, b = outcomes(control), outcomes(trial)
    if a.keys() != b.keys():
        raise ValueError("Mismatched policy populations")
    return sorted(key for key in a if a[key] and not b[key])


def safe(summary):
    return (
        summary["failures"] == 0
        and summary["denial_accuracy"] == 1
        and summary["diagnostics"]["invalid_sources"] == 0
    )


def select(control, variants):
    if len(variants) != len(GRID) or not safe(control):
        raise ValueError("Invalid development comparison")
    for summary in [control, *variants]:
        ids = [row["case_id"] for row in summary["queries"]]
        if (
            len(ids) != 60
            or len(set(ids)) != 60
            or any(not key.startswith("development-") for key in ids)
            or ids != [row["case_id"] for row in control["queries"]]
        ):
            raise ValueError("Development partition required")

    def priority(i):
        m = at_three(variants[i])
        return m["recall"], m["reciprocal_rank"], m["ndcg"], -i

    eligible = [i for i, s in enumerate(variants) if safe(s) and not regressions(control, s)]
    if not eligible:
        raise ValueError("No eligible development configuration")
    return max(eligible, key=priority)


def decision(base, trial, resources):
    a, b = (at_three(item["partitions"]["evaluation"]["summary"]) for item in (base, trial))
    lost = regressions(base["overall"], trial["overall"])
    checks = dict(
        recall=b["recall"] >= a["recall"] + GATES["recall_gain"],
        mrr=b["reciprocal_rank"] >= a["reciprocal_rank"],
        latency=resources["latency_ratio"] <= GATES["latency_ratio"],
        memory=resources["extra_bytes"] <= GATES["extra_bytes"],
        authorization=trial["overall"]["denial_accuracy"] == 1
        and not trial["overall"]["diagnostics"]["invalid_sources"],
        abstention=not any(key.split("-")[1] in {"unsupported", "ambiguous"} for key in lost),
        operational=safe(trial["overall"])
        and trial["operational"] == base["operational"]
        and not resources["errors"],
    )
    return dict(
        checks=checks,
        policy_losses=lost,
        thresholds=GATES,
        recommendation="A" if all(checks.values()) else "B",
    )
