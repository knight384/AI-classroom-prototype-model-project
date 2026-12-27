import json
import math

import pytest
from pydantic import ValidationError

from experiments.retrieval.contracts import Case, Config, Hit, Judgment, Query, Report, Response
from experiments.retrieval.fixtures import (
    COPY,
    FORMULA,
    GOLD,
    OTHER,
    PASSAGES,
    QUESTION,
    SOURCES,
    UNIT,
    anchor,
    example,
    probes,
    ranking,
)
from experiments.retrieval.runner import evaluate, synthetic

DEFAULT_CONFIG = Config()


def run(*passages, case=None, config=DEFAULT_CONFIG):
    return evaluate(
        (case or example("test"),), lambda _: ranking(*passages), adapter_id="test", config=config
    ).results[0]


def test_duplicate_oracle():
    first, third, last = run(UNIT, UNIT, FORMULA).metrics
    assert first.precision == first.ndcg == 1
    assert first.recall == 0.5
    assert third.precision == 2 / 3
    assert third.recall == third.hit == third.reciprocal_rank == 1
    assert third.average_precision == pytest.approx(5 / 6, abs=1e-9)
    assert third.dcg == 7.5
    assert third.ndcg == pytest.approx(7.5 / (7 + 1 / math.log2(3)), abs=1e-9)
    assert last.precision == 2 / 6
    assert run(UNIT, UNIT, UNIT).metrics[1].recall == 0.5


def test_late_and_ideal_pool_includes_missing():
    first, third, _ = run(OTHER, FORMULA).metrics
    assert first.hit == 0
    assert third.reciprocal_rank == 0.5
    assert third.average_precision == 0.25
    assert third.ndcg == pytest.approx((1 / math.log2(3)) / (7 + 1 / math.log2(3)), abs=1e-9)
    assert run(FORMULA).metrics[0].ndcg == 1 / 7
    assert run(FORMULA, config=Config(relevance="binary")).metrics[0].ndcg == 1
    assert run(UNIT, FORMULA).metrics[1].ndcg == 1


def test_same_words_wrong_document_and_equivalent_anchors():
    assert UNIT.document != COPY.document and PASSAGES[UNIT.chunk] == PASSAGES[COPY.chunk]
    assert run(COPY).metrics[0].hit == 0
    c = Case(
        query=example("x").query,
        sources=SOURCES,
        judgments=(*GOLD[:3], Judgment(passage=COPY, grade=3, group="unit")),
    )
    result = run(COPY, UNIT, case=c)
    assert result.metrics[1].precision == 1 / 3
    assert result.diagnostics.duplicates == 1


@pytest.mark.parametrize(
    ("p", "field"),
    [
        (anchor("missing"), "unknown_source"),
        (anchor("removed"), "withdrawn"),
        (anchor("foreign"), "unauthorized"),
        (anchor(revision="r0"), "stale_revision"),
        (anchor(chunk="unknown"), "unknown_chunk"),
        (anchor(offset=9), "ambiguous"),
    ],
)
def test_invalid_costs_whole_query(p, field):
    row = run(UNIT, p)
    assert row.outcome == "invalid"
    assert row.diagnostics.invalid_sources == getattr(row.diagnostics, field) == 1
    assert all(m.dcg == m.precision == m.recall == 0 for m in row.metrics)


@pytest.mark.parametrize("cuts", [(), (0,), (-1,), (7,), (True,), (1, 1), (3, 1)])
def test_cutoffs(cuts):
    with pytest.raises(ValidationError):
        Config(cutoffs=cuts)


def test_invalid_catalog():
    for js in [
        (),
        (*GOLD, GOLD[0]),
        (*GOLD, Judgment(passage=anchor("foreign"), grade=2, group="bad")),
        (Judgment(passage=anchor(revision="old"), grade=1, group="old"),),
    ]:
        with pytest.raises(ValidationError):
            Case(query=example("x").query, sources=SOURCES, judgments=js)
    with pytest.raises(ValidationError):
        Query(case_id=" ", question="q", owner="ada", documents=())
    with pytest.raises(ValidationError):
        Judgment(passage=UNIT, grade=4, group="unit")
    with pytest.raises(ValidationError):
        Hit(passage=UNIT, score=float("nan"))


def test_policy_cohorts_not_zero_quality():
    no = Case(query=example("zero").query, sources=SOURCES, judgments=GOLD[2:], expected="abstain")
    denied = Case(
        query=Query(case_id="deny", owner="ada", question="q", documents=("foreign",)),
        sources=SOURCES,
        judgments=(),
        expected="deny",
    )
    report = evaluate(
        [no, denied],
        synthetic({"zero": ranking(), "deny": Response(denied=True)}),
        adapter_id="policy",
    )
    assert report.summary.macro == ()
    assert report.summary.duplicate_rate is None
    assert report.summary.abstention_accuracy == report.summary.denial_accuracy == 1
    assert report.summary.empty_rate == 0.5
    assert run(OTHER, case=no).passed_policy is False
    assert run(case=denied).outcome == "expected_denial"


@pytest.mark.parametrize("cases", [(), (example("x"), example("x"))])
def test_invalid_manifest(cases):
    with pytest.raises(ValueError):
        evaluate(cases, synthetic({}), adapter_id="test")


def test_errors_and_empty_in_denominator():
    def adapter(q):
        if q.case_id == "error":
            raise RuntimeError("sensitive payload")
        if q.case_id == "timeout":
            raise TimeoutError
        return {"good": ranking(UNIT, FORMULA), "empty": ranking(), "bad": "malformed"}.get(
            q.case_id
        )

    report = evaluate(
        map(example, ["error", "good", "timeout", "bad", "missing", "empty"]),
        adapter,
        adapter_id="fault",
    )
    assert report.summary.failures == 4
    assert report.summary.empty_rate == 1 / 6
    assert report.summary.macro[1].recall == report.summary.macro[1].reciprocal_rank == 1 / 6
    assert "sensitive" not in report.model_dump_json()


def test_ties_and_serialization():
    def tied(pair):
        return Response(hits=tuple(Hit(passage=p, score=1.0) for p in pair))

    cases, rows = probes()
    timings = []
    rows["ideal"] = tied((FORMULA, UNIT))
    a = evaluate(cases, synthetic(rows), adapter_id="fixture", timings=timings)
    rows["ideal"] = tied((UNIT, FORMULA))
    b = evaluate(reversed(cases), synthetic(rows), adapter_id="fixture")
    assert a.model_dump_json() == b.model_dump_json()
    assert len(timings) == len(cases)
    assert a.summary.diagnostics.invalid_sources == 4
    assert a.summary.diagnostics.duplicates == 1
    assert a.summary.macro[1].recall == pytest.approx(3 / 9)
    raw = a.model_dump_json()
    assert QUESTION not in raw and all(text not in raw for text in PASSAGES.values())
    assert Report.model_validate_json(raw) == a
    json.dumps(json.loads(raw), allow_nan=False)
