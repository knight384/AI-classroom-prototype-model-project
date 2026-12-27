import asyncio
from copy import deepcopy
from math import log
from uuid import UUID

import pytest
from pydantic import ValidationError

from experiments.retrieval.benchmark.adapter import store
from experiments.retrieval.benchmark.dataset import load
from experiments.retrieval.benchmark.run import encode
from experiments.retrieval.comparison.bm25 import Parameters, candidate, scores
from experiments.retrieval.comparison.policy import GRID, decision, regressions, select
from experiments.retrieval.comparison.run import freeze, identity, locked, save

P = GRID[0]


def test_oracle():
    # N=2, df=1 gives ln(2). Equal lengths eliminate normalization.
    assert scores("Ω Ω", ["Ω x", "x x"], P) == pytest.approx([log(2), 0])
    assert scores("x", ["x x", "x y"], P) == pytest.approx([log(1.2) * 4.4 / 3.2, log(1.2)])
    assert scores("V", ["v", "V x y"], P) == pytest.approx(
        [log(1.2) * 2.2 / 1.75, log(1.2) * 2.2 / 2.65]
    )


def test_frequency_and_length():
    one, two, three = scores("I", ["I x x", "I I x", "I I I"], P)
    assert 0 < three - two < two - one
    assert scores("I", ["I", "I y y"], GRID[-1]) == pytest.approx([log(1.2)] * 2)
    assert scores("r", ["r", "x"], P)[0] > scores("r", ["r", "r"], P)[0]


@pytest.mark.parametrize(
    ("k", "b"),
    [
        (0, 0),
        (-1, 1),
        (11, 0.5),
        (1, -0.1),
        (1, 1.1),
        (float("inf"), 1),
        (1, float("nan")),
        (True, 0),
    ],
)
def test_bad_parameters(k, b):
    with pytest.raises(ValidationError):
        Parameters(k1=k, b=b)


def test_empty():
    assert scores("x", [], P) == []
    assert scores("!!!", ["x", "y"], P) == [0, 0]
    assert scores("x", ["", "+"], P) == [0, 0]


def test_scope_and_tie():
    async def check():
        docs, cases = load()
        query = cases[5].query.model_copy(update={"question": "points"})
        async with store(docs) as repo:
            first = await candidate(repo, query, params=P)
            assert first == await candidate(repo, query, params=P)
            assert len(first.hits) == 2
            assert {h.passage for h in first.hits} == {
                j.passage for j in cases[5].judgments if j.grade
            }
            for c in cases[8:10]:
                assert (await candidate(repo, c.query, params=P)).denied
        subset = tuple(d for d in docs if d.source.document in query.documents)
        async with store(subset) as repo:
            assert first == await candidate(repo, query, params=P)

        class Pages:
            count = 0

            async def source_pages(self, owner, ids):
                self.count += 1
                return [(UUID(key), "sheet", ["same"]) for key in reversed(query.documents)]

        same = await candidate(Pages(), query.model_copy(update={"question": "same"}), params=P)
        assert [h.passage.document for h in same.hits] == sorted(query.documents)

        class Changed(Pages):
            async def source_pages(self, owner, ids):
                rows = await super().source_pages(owner, ids)
                if self.count == 2:
                    rows[0][2][0] = "edited"
                return rows

        assert (await candidate(Changed(), query, params=P)).denied

    asyncio.run(check())


def summary():
    return dict(
        macro=[dict(k=3, recall=0.5, reciprocal_rank=0.8, ndcg=0.8)],
        diagnostics=dict(invalid_sources=0),
        denial_accuracy=1,
        failures=0,
        queries=[
            dict(case_id=f"development-unsupported-{n}", passed_policy=n % 2 == 0)
            for n in range(60)
        ],
    )


def test_freeze(tmp_path):
    data = dict(summaries=[summary() for _ in range(5)], grid=identity()["grid"])
    record = freeze(data)
    assert record["index"] == 0
    assert encode(record) == encode(freeze(data))
    save(tmp_path / "development.json", data)
    record["index"] = 1
    save(tmp_path / "freeze.json", record)
    with pytest.raises(ValueError, match="freeze"):
        locked(tmp_path)


def test_partition_isolation():
    s = summary()
    s["queries"][0]["case_id"] = "evaluation-unsupported-0"
    with pytest.raises(ValueError, match="Development"):
        select(s, [s] * 4)


def test_decisions():
    base = dict(
        overall=summary(), partitions={"evaluation": {"summary": summary()}}, operational={}
    )
    trial = deepcopy(base)
    resources = dict(errors=0, latency_ratio=1.25, extra_bytes=32 * 1024**2)

    def verdict():
        return decision(base, trial, resources)["recommendation"]

    assert verdict() == "B"
    metric = trial["partitions"]["evaluation"]["summary"]["macro"][0]
    metric["recall"] = 0.55
    assert verdict() == "A"
    for key in resources:
        resources[key] += 1
        assert verdict() == "B"
        resources[key] -= 1
    metric["reciprocal_rank"] = 0.799
    assert verdict() == "B"
    metric["reciprocal_rank"] = 0.8
    trial["overall"]["denial_accuracy"] = 0.99
    assert verdict() == "B"
    trial["overall"]["denial_accuracy"] = 1
    a, b = trial["overall"]["queries"][:2]
    a["passed_policy"] = False
    b["passed_policy"] = True
    assert regressions(base["overall"], trial["overall"]) == [a["case_id"]]
    assert verdict() == "B"
