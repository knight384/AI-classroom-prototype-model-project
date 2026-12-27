import asyncio
from collections import Counter
from uuid import UUID

import pytest
from pydantic import TypeAdapter, ValidationError

from classroom.study_retrieval import retrieve
from experiments.retrieval.benchmark.adapter import lexical, store
from experiments.retrieval.benchmark.dataset import (
    CATEGORIES,
    ROOT,
    Family,
    compile_cases,
    load,
    manifest,
)
from experiments.retrieval.benchmark.probes import probes
from experiments.retrieval.benchmark.run import benchmark, encode, summarize
from experiments.retrieval.contracts import Case, Query


def test_snapshot():
    docs, cases = load()
    hashes = manifest(docs, cases)
    assert (
        hashes["dataset_sha256"]
        == "9f54d094be69319af9f67691e8f442489bc638331ed78ae416f94a3d0f3a840e"
    )
    assert (
        hashes["corpus_sha256"]
        == "5b7d0cd7d671cbf1a8333215f5058b3e496ab325fcc8b9c7f4710cfdabbd405d"
    )
    assert len({c.query.case_id for c in cases}) == 120
    assert len({d.source.document for d in docs}) == 48
    assert len({c.query.question for c in cases}) == 120
    for part in ("development", "evaluation"):
        subset = [c for c in cases if c.query.case_id.startswith(part)]
        assert Counter(c.expected for c in subset) == {"answer": 36, "abstain": 12, "deny": 12}
        assert Counter(c.query.case_id.split("-")[1] for c in subset) == dict.fromkeys(
            CATEGORIES, 6
        )
        for c in subset:
            groups = {j.group for j in c.judgments if j.grade}
            key = c.query.case_id.split("-")[1]
            assert len(groups) == (
                2 if key in ("calculation", "conflict") else int(c.expected == "answer")
            )
            assert Case.model_validate_json(c.model_dump_json()) == c


@pytest.mark.parametrize("field", ["split", "family", "pages", "questions"])
def test_leakage(field):
    families = TypeAdapter(tuple[Family, ...]).validate_json((ROOT / "families.json").read_bytes())
    changed = families[-1].model_copy(update={field: getattr(families[0], field)})
    with pytest.raises(ValueError):
        compile_cases((*families[:-1], changed))


def test_invalid_family():
    with pytest.raises(ValidationError):
        Family(family="invalid", split="development", pages=(), questions=())


def test_adapter():
    async def check():
        docs, cases = load()
        async with store(docs) as repo:
            q = cases[0].query
            request = Query(
                case_id="manual", owner=q.owner, documents=q.documents, question="COULOMB!"
            )
            response = await lexical(repo, request)
            assert [h.passage.page for h in response.hits] == [1]
            assert not (await lexical(repo, request.model_copy(update={"question": "µF"}))).hits
            for case in cases[:8]:
                query = case.query
                direct = await retrieve(
                    repo, UUID(query.owner), tuple(map(UUID, query.documents)), query.question
                )
                ranking = await lexical(repo, query)
                assert [h.passage.chunk for h in ranking.hits] == [m.id.hex for m in direct]
                assert await lexical(repo, query) == ranking
            results = await probes(repo, cases)
            assert len(results["checks"]) == 12 and all(results["checks"].values())
            assert Counter(results["injected"].values()) == dict.fromkeys(
                ["error", "timeout", "missing", "invalid"], 3
            )

    asyncio.run(check())


def test_missing_does_not_improve_scores():
    _, cases = load()
    summary = summarize(cases, {})
    assert summary["failures"] == 120 and summary["answerable"] == 72
    assert summary["macro"][0]["recall"] == 0


def test_end_to_end():
    a, perf = asyncio.run(benchmark())
    b, _ = asyncio.run(benchmark())
    assert encode(a) == encode(b)
    assert perf["first"]["calls"] == 120 and perf["warm"]["calls"] == 600
    assert a["overall"]["cases"] == 120 and a["overall"]["failures"] == 0
    assert a["overall"]["denial_accuracy"] == 1
    assert not any(a["changed_rows"])
    assert "median_ms" not in encode(a)
