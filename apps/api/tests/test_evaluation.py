import asyncio
import sys

import pytest
from workflow_support import WorkflowProvider

from classroom.providers.contracts import GenerationRequest, Outcome, ProviderError
from experiments import classroom_demo, evaluate_classroom


def test_reference_expected_answers_and_retest_checks():
    result = evaluate_classroom.reference_summary()
    answer_index = {"A": 0, "B": 1, "C": 2, "D": 3}
    assert [case["options"][answer_index[case["key"]]] for case in result["fixtures"]] == [
        "2 A",
        "4 V",
        "4 Ω",
        "6 V",
        "12 W",
        "It stays the same",
        "Resistance is constant",
        "20 C",
    ]
    assert result["retest_is_structurally_fresh"]
    assert result["reflection_is_unrelated"]
    assert result["educational_review"] == "manual_review_required"


@pytest.mark.parametrize(("requests", "tokens"), [(1, 30), (4, 15)])
def test_budget_is_reserved_before_concurrent_provider_calls(requests, tokens):
    async def run():
        actual = WorkflowProvider()
        provider = evaluate_classroom.BudgetedProvider(actual, requests, tokens, 10)
        results = await asyncio.gather(
            *(provider.generate_text(GenerationRequest(prompt="{}")) for _ in range(3)),
            return_exceptions=True,
        )
        assert actual.calls == ["teach"]
        assert provider.dispatched == 1
        assert provider.reserved == 10
        assert len(provider.metadata) == 1
        assert all(
            isinstance(error, ProviderError) and error.outcome == Outcome.QUOTA_EXHAUSTED
            for error in results[1:]
        )

    asyncio.run(run())


@pytest.mark.parametrize(
    ("module", "flags"),
    [(classroom_demo, []), (evaluate_classroom, ["--live"])],
)
def test_provider_credentials_required_for_explicit_live_commands(module, flags, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///classroom.sqlite")
    monkeypatch.setattr(sys, "argv", [module.__name__, *flags])
    with pytest.raises(SystemExit, match="Blocked: configure GEMINI_API_KEY"):
        module.main()
