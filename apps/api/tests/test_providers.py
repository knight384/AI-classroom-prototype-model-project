import asyncio
import logging
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import httpx2
import pytest
from google.genai import errors, types
from pydantic import BaseModel, Field, RootModel, ValidationError

from classroom.config import Settings
from classroom.providers.contracts import GenerationRequest, Outcome, ProviderError
from classroom.providers.factory import open_provider
from classroom.providers.gemini import GeminiProvider

REQUEST = GenerationRequest(prompt="synthetic prompt private marker", system_instruction="system")


class Inner(BaseModel):
    count: int = Field(gt=0)


class Fact(BaseModel):
    detail: Inner


def settings(**overrides):
    return Settings(_env_file=None, **{"llm_retry_backoff_seconds": 0.01, **overrides})


def reply(text=None, *, usage=None, finish_reason=None, block_reason=None):
    return types.GenerateContentResponse(
        candidates=(
            [
                types.Candidate(
                    content=types.Content(parts=[types.Part(text=text)]),
                    finish_reason=finish_reason,
                )
            ]
            if text is not None or finish_reason is not None
            else None
        ),
        usage_metadata=usage,
        prompt_feedback={"block_reason": block_reason} if block_reason else None,
    )


def api_error(code, details=(), response=None):
    return errors.APIError(
        code, {"error": {"message": "upstream private marker", "details": list(details)}}, response
    )


def provider(*responses, **overrides):
    generate = AsyncMock(side_effect=list(responses))
    client = SimpleNamespace(models=SimpleNamespace(generate_content=generate))
    return GeminiProvider(client, settings(**overrides)), generate


def test_text_options_and_zero_usage():
    result, sdk = provider(reply("Current flows.", usage={"prompt_token_count": 0}))
    request = REQUEST.model_copy(
        update={"model": "other-model", "temperature": 0, "max_output_tokens": 1000}
    )
    answer = asyncio.run(result.generate_text(request))
    call = sdk.await_args.kwargs
    assert call["contents"] == REQUEST.prompt
    assert call["config"].system_instruction == "system"
    assert call["config"].temperature == 0
    assert call["config"].max_output_tokens == 512
    assert call["model"] == answer.metadata.model == "other-model"
    assert answer.value == "Current flows."
    assert answer.metadata.usage.input_tokens == 0
    assert answer.metadata.usage.total_tokens is None
    assert answer.metadata.outcome == Outcome.SUCCESS


def test_structured_and_missing_metadata():
    result, sdk = provider(reply('{"detail":{"count":2}}'))
    answer = asyncio.run(result.generate_structured(REQUEST, Fact))
    assert answer.value.detail.count == 2
    assert answer.metadata.usage is None
    config = sdk.await_args.kwargs["config"]
    assert config.response_mime_type == "application/json"
    assert config.response_json_schema["additionalProperties"] is False
    assert "detail" in config.response_json_schema["properties"]


@pytest.mark.parametrize(
    ("text", "outcome"),
    [
        ("{invalid", Outcome.INVALID_JSON),
        ('{"detail":{"count":0}}', Outcome.SCHEMA_VALIDATION),
        ('{"detail":{"count":"2"}}', Outcome.SCHEMA_VALIDATION),
        ('{"detail":{"count":2,"extra":1}}', Outcome.SCHEMA_VALIDATION),
        ('{"detail":{"count":2},"extra":1}', Outcome.SCHEMA_VALIDATION),
        ("{}", Outcome.SCHEMA_VALIDATION),
    ],
)
def test_invalid_output_is_not_retried(text, outcome):
    result, sdk = provider(reply(text, usage={"total_token_count": 8}))
    with pytest.raises(ProviderError) as error:
        asyncio.run(result.generate_structured(REQUEST, Fact))
    assert error.value.outcome == outcome
    assert error.value.metadata.usage.total_tokens == 8
    assert sdk.await_count == 1


def test_invalid_schema_fails_before_sdk():
    result, sdk = provider()
    with pytest.raises(ProviderError) as error:
        asyncio.run(result.generate_structured(REQUEST, RootModel[list[str]]))
    assert error.value.outcome == Outcome.INVALID_SCHEMA
    sdk.assert_not_awaited()


@pytest.mark.parametrize(
    ("response", "outcome"),
    [
        (reply("  "), Outcome.EMPTY_RESPONSE),
        (reply(block_reason="SAFETY"), Outcome.REFUSAL),
        (reply("partial", finish_reason="SAFETY"), Outcome.REFUSAL),
        (reply("partial", finish_reason="MAX_TOKENS"), Outcome.INCOMPLETE_RESPONSE),
    ],
)
def test_empty_refused_or_truncated(response, outcome):
    result, sdk = provider(response)
    with pytest.raises(ProviderError) as error:
        asyncio.run(result.generate_text(REQUEST))
    assert error.value.outcome == outcome
    assert sdk.await_count == 1


@pytest.mark.parametrize(
    ("failure", "outcome"),
    [
        (api_error(401), Outcome.AUTHENTICATION),
        (api_error(400, [{"reason": "API_KEY_INVALID"}]), Outcome.AUTHENTICATION),
        (api_error(403), Outcome.PERMISSION),
        (api_error(404), Outcome.INVALID_MODEL),
        (api_error(400), Outcome.INVALID_REQUEST),
        (api_error(429, [{"reason": "DAILY_LIMIT_EXCEEDED"}]), Outcome.QUOTA_EXHAUSTED),
    ],
)
def test_permanent_error_is_redacted(failure, outcome, caplog):
    result, sdk = provider(failure)
    with caplog.at_level(logging.INFO), pytest.raises(ProviderError) as error:
        asyncio.run(result.generate_text(REQUEST))
    assert error.value.outcome == outcome
    assert error.value.metadata.retry_count == 0
    assert "private marker" not in caplog.text + str(error.value)
    assert error.value.metadata.request_id in caplog.text
    assert sdk.await_count == 1


@pytest.mark.parametrize(
    "failure", [api_error(429), api_error(503), httpx2.ConnectError("network")]
)
def test_transient_retry_succeeds(failure):
    result, sdk = provider(failure, reply("OK"))
    answer = asyncio.run(result.generate_text(REQUEST))
    assert answer.metadata.retry_count == 1
    assert sdk.await_count == 2


def test_retry_exhaustion():
    result, sdk = provider(api_error(503), api_error(503), llm_max_retries=1)
    with pytest.raises(ProviderError) as error:
        asyncio.run(result.generate_text(REQUEST))
    assert error.value.outcome == Outcome.UNAVAILABLE
    assert error.value.metadata.retry_count == 1
    assert sdk.await_count == 2


@pytest.mark.parametrize(
    "failure",
    [
        api_error(429, [{"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "2s"}]),
        api_error(429, response=httpx2.Response(429, headers={"Retry-After": "2"})),
    ],
)
def test_provider_retry_hint_outside_deadline_is_not_ignored(failure):
    result, sdk = provider(failure)
    with pytest.raises(ProviderError) as error:
        asyncio.run(result.generate_text(GenerationRequest(prompt="x", timeout_seconds=0.25)))
    assert error.value.outcome == Outcome.RATE_LIMIT
    assert sdk.await_count == 1


def test_overall_timeout():
    result, sdk = provider()

    async def stalled(**kwargs):
        await asyncio.Event().wait()

    sdk.side_effect = stalled
    with pytest.raises(ProviderError) as error:
        asyncio.run(result.generate_text(GenerationRequest(prompt="x", timeout_seconds=0.02)))
    assert error.value.outcome == Outcome.TIMEOUT


def test_cancellation_and_slot_recovery(caplog):
    result, sdk = provider(llm_max_concurrency=1)

    async def run():
        started = asyncio.Event()

        async def stalled(**kwargs):
            started.set()
            await asyncio.Event().wait()

        sdk.side_effect = stalled
        task = asyncio.create_task(result.generate_text(REQUEST))
        await started.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        sdk.side_effect = [reply("OK")]
        assert (await result.generate_text(REQUEST)).value == "OK"

    with caplog.at_level(logging.INFO):
        asyncio.run(run())
    assert '"outcome":"cancelled"' in caplog.text
    assert "private marker" not in caplog.text


def test_concurrency_cap_queue_deadline_and_isolated_usage():
    result, sdk = provider(llm_max_concurrency=2)

    async def run():
        both_started = asyncio.Event()
        release = asyncio.Event()
        active = 0

        async def generate(**kwargs):
            nonlocal active
            active += 1
            assert active <= 2
            if active == 2:
                both_started.set()
            try:
                await release.wait()
                content = kwargs["contents"]
                return reply(content, usage={"total_token_count": len(content)})
            finally:
                active -= 1

        sdk.side_effect = generate
        one = asyncio.create_task(result.generate_text(GenerationRequest(prompt="one")))
        two = asyncio.create_task(result.generate_text(GenerationRequest(prompt="second")))
        try:
            await asyncio.wait_for(both_started.wait(), timeout=1)
            with pytest.raises(ProviderError) as error:
                await result.generate_text(GenerationRequest(prompt="queued", timeout_seconds=0.02))
            assert error.value.outcome == Outcome.TIMEOUT
            assert sdk.await_count == 2
        finally:
            release.set()
        a, b = await asyncio.gather(one, two)
        assert a.metadata.request_id != b.metadata.request_id
        assert (a.metadata.usage.total_tokens, b.metadata.usage.total_tokens) == (3, 6)

    asyncio.run(run())


@pytest.mark.parametrize(
    "override",
    [
        {"llm_provider": "other"},
        {"llm_timeout_seconds": 0},
        {"llm_max_retries": -1},
        {"llm_retry_backoff_seconds": 0},
        {"llm_temperature": 3},
        {"llm_max_output_tokens": 0},
        {"llm_max_concurrency": 0},
    ],
)
def test_invalid_provider_config(override):
    with pytest.raises(ValidationError):
        settings(**override)


def test_factory_cleanup_and_sdk_retries_disabled(monkeypatch):
    sdk = MagicMock()
    sdk.aio.__aenter__.return_value = SimpleNamespace(
        models=SimpleNamespace(generate_content=AsyncMock(return_value=reply("OK")))
    )
    create = MagicMock(return_value=sdk)
    monkeypatch.setattr("classroom.providers.factory.genai.Client", create)

    async def run():
        with pytest.raises(RuntimeError):
            async with open_provider(settings(gemini_api_key="synthetic-test-value")) as llm:
                assert (await llm.generate_text(REQUEST)).value == "OK"
                raise RuntimeError("consumer failure")

    asyncio.run(run())
    sdk.aio.__aexit__.assert_awaited_once()
    sdk.__exit__.assert_called_once()
    assert create.call_args.kwargs["http_options"].retry_options.attempts == 1
    assert create.call_args.kwargs["vertexai"] is False


def test_factory_rejects_missing_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    async def run():
        async with open_provider(settings()):
            pytest.fail("A provider was opened without credentials")

    with pytest.raises(ProviderError) as error:
        asyncio.run(run())
    assert error.value.outcome == Outcome.CONFIGURATION
