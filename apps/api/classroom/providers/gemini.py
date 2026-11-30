import asyncio
import logging
import math
import random
from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from uuid import uuid4

import httpx2
from google.genai import errors, types
from google.genai.client import AsyncClient
from pydantic import BaseModel, ValidationError
from pydantic.errors import PydanticUserError

from classroom.config import Settings
from classroom.providers.contracts import (
    GenerationRequest,
    GenerationResult,
    Outcome,
    ProviderError,
    RequestMetadata,
    TokenUsage,
)

logger = logging.getLogger(__name__)
TRANSIENT = {Outcome.RATE_LIMIT, Outcome.UNAVAILABLE, Outcome.NETWORK, Outcome.TIMEOUT}


def _error_details(error: errors.APIError) -> list[dict]:
    if not isinstance(error.details, Mapping):
        return []
    body = error.details.get("error", error.details)
    details = body.get("details", []) if isinstance(body, Mapping) else []
    return [item for item in details if isinstance(item, dict)] if isinstance(details, list) else []


def _retry_after(error: errors.APIError, details: list[dict]) -> float:
    values = []
    raw = getattr(error.response, "headers", {}).get("Retry-After")
    if raw:
        try:
            values.append(float(raw))
        except ValueError:
            try:
                values.append((parsedate_to_datetime(raw) - datetime.now(UTC)).total_seconds())
            except (ValueError, TypeError, OverflowError):
                pass
    for detail in details:
        if str(detail.get("@type", "")).endswith("RetryInfo"):
            try:
                values.append(float(str(detail.get("retryDelay", "")).removesuffix("s")))
            except ValueError:
                pass
    return max((value for value in values if value >= 0 and math.isfinite(value)), default=0.0)


def _classify(error: errors.APIError, details: list[dict]) -> Outcome:
    reasons = {str(item.get("reason", "")) for item in details}
    if error.code == 401 or "API_KEY_INVALID" in reasons:
        return Outcome.AUTHENTICATION
    if error.code == 403:
        return Outcome.PERMISSION
    if error.code == 404:
        return Outcome.INVALID_MODEL
    if error.code in (400, 422):
        return Outcome.INVALID_REQUEST
    if error.code == 429:
        if reasons & {"QUOTA_EXCEEDED", "BILLING_DISABLED", "DAILY_LIMIT_EXCEEDED"}:
            return Outcome.QUOTA_EXHAUSTED
        for item in details:
            violations = item.get("violations", [])
            if isinstance(violations, list) and any(
                "perday" in str(violation.get("quotaId", "")).lower()
                for violation in violations
                if isinstance(violation, dict)
            ):
                return Outcome.QUOTA_EXHAUSTED
        return Outcome.RATE_LIMIT
    if error.code in (408, 504):
        return Outcome.TIMEOUT
    if error.code in (500, 502, 503):
        return Outcome.UNAVAILABLE
    return Outcome.PROVIDER_ERROR


def _usage(response: types.GenerateContentResponse) -> TokenUsage | None:
    usage = response.usage_metadata
    if usage is None:
        return None
    return TokenUsage(
        input_tokens=usage.prompt_token_count,
        output_tokens=usage.candidates_token_count,
        thinking_tokens=usage.thoughts_token_count,
        total_tokens=usage.total_token_count,
    )


def _extract_text(response: types.GenerateContentResponse) -> str:
    feedback = response.prompt_feedback
    if feedback and feedback.block_reason not in (None, "BLOCKED_REASON_UNSPECIFIED"):
        raise ProviderError(Outcome.REFUSAL)
    candidates = response.candidates or []
    if candidates:
        reason = candidates[0].finish_reason
        if reason in {
            "SAFETY",
            "RECITATION",
            "BLOCKLIST",
            "PROHIBITED_CONTENT",
            "SPII",
            "MODEL_ARMOR",
            "IMAGE_SAFETY",
            "IMAGE_PROHIBITED_CONTENT",
            "IMAGE_RECITATION",
        }:
            raise ProviderError(Outcome.REFUSAL)
        if reason not in (None, "STOP", "FINISH_REASON_UNSPECIFIED"):
            raise ProviderError(Outcome.INCOMPLETE_RESPONSE)
    text = response.text
    if not text or not text.strip():
        raise ProviderError(Outcome.EMPTY_RESPONSE)
    return text


def _validate[T: BaseModel](text: str, response_model: type[T]) -> T:
    try:
        return response_model.model_validate_json(text, strict=True, extra="forbid")
    except ValidationError as exc:
        kind = (
            Outcome.INVALID_JSON
            if any(error["type"] == "json_invalid" for error in exc.errors(include_input=False))
            else Outcome.SCHEMA_VALIDATION
        )
        raise ProviderError(kind) from None


class GeminiProvider:
    def __init__(self, client: AsyncClient, settings: Settings) -> None:
        self._client = client
        self._settings = settings
        self._slots = asyncio.Semaphore(settings.llm_max_concurrency)

    async def generate_text(self, request: GenerationRequest) -> GenerationResult[str]:
        return await self._generate(request, str)

    async def generate_structured[T: BaseModel](
        self, request: GenerationRequest, response_model: type[T]
    ) -> GenerationResult[T]:
        return await self._generate(
            request, lambda text: _validate(text, response_model), response_model
        )

    async def _generate[T](
        self,
        request: GenerationRequest,
        parse: Callable[[str], T],
        response_model: type[BaseModel] | None = None,
    ) -> GenerationResult[T]:
        settings = self._settings
        model = request.model or settings.gemini_model
        loop = asyncio.get_running_loop()
        started = loop.time()
        deadline = started + min(
            request.timeout_seconds or settings.llm_timeout_seconds, settings.llm_timeout_seconds
        )
        request_id = uuid4().hex
        attempts = 0
        usage = None

        def metadata(outcome: Outcome) -> RequestMetadata:
            result = RequestMetadata(
                provider="gemini",
                model=model,
                request_id=request_id,
                duration_seconds=loop.time() - started,
                retry_count=max(attempts - 1, 0),
                outcome=outcome,
                usage=usage,
            )
            logger.info("llm.request %s", result.model_dump_json())
            return result

        try:
            async with asyncio.timeout_at(deadline):
                schema = None
                if response_model is not None:
                    try:
                        schema = response_model.model_json_schema()
                    except (PydanticUserError, TypeError, ValueError):
                        raise ProviderError(Outcome.INVALID_SCHEMA) from None
                    if schema.get("type") != "object" or not schema.get("properties"):
                        raise ProviderError(Outcome.INVALID_SCHEMA)
                    schema["additionalProperties"] = False
                config = types.GenerateContentConfig(
                    system_instruction=request.system_instruction,
                    temperature=(
                        settings.llm_temperature
                        if request.temperature is None
                        else request.temperature
                    ),
                    max_output_tokens=min(
                        request.max_output_tokens or settings.llm_max_output_tokens,
                        settings.llm_max_output_tokens,
                    ),
                    response_mime_type="application/json" if schema is not None else None,
                    response_json_schema=schema,
                )
                while True:
                    async with self._slots:
                        attempts += 1
                        try:
                            response = await self._client.models.generate_content(
                                model=model, contents=request.prompt, config=config
                            )
                        except errors.APIError as exc:
                            details = _error_details(exc)
                            outcome = _classify(exc, details)
                            retry_after = _retry_after(exc, details)
                        except (httpx2.TimeoutException, TimeoutError):
                            outcome, retry_after = Outcome.TIMEOUT, 0.0
                        except (httpx2.TransportError, OSError):
                            outcome, retry_after = Outcome.NETWORK, 0.0
                        except (TypeError, ValueError):
                            raise ProviderError(Outcome.INVALID_REQUEST) from None
                        else:
                            usage = _usage(response)
                            value = parse(_extract_text(response))
                            return GenerationResult(value=value, metadata=metadata(Outcome.SUCCESS))
                    if outcome not in TRANSIENT or attempts > settings.llm_max_retries:
                        raise ProviderError(outcome)
                    cap = min(10.0, settings.llm_retry_backoff_seconds * 2 ** (attempts - 1))
                    delay = max(retry_after, random.uniform(0.0, cap))
                    if delay >= deadline - loop.time():
                        raise ProviderError(outcome)
                    await asyncio.sleep(delay)
        except asyncio.CancelledError:
            metadata(Outcome.CANCELLED)
            raise
        except TimeoutError:
            raise ProviderError(Outcome.TIMEOUT, metadata(Outcome.TIMEOUT)) from None
        except ProviderError as exc:
            raise ProviderError(exc.outcome, metadata(exc.outcome)) from None
        except Exception:
            raise ProviderError(Outcome.PROVIDER_ERROR, metadata(Outcome.PROVIDER_ERROR)) from None
