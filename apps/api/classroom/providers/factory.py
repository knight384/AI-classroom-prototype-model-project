from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from google import genai
from google.genai import types

from classroom.config import Settings
from classroom.providers.contracts import LLMProvider, Outcome, ProviderError
from classroom.providers.gemini import GeminiProvider


@asynccontextmanager
async def open_provider(settings: Settings) -> AsyncIterator[LLMProvider]:
    if settings.llm_provider != "gemini" or settings.gemini_api_key is None:
        raise ProviderError(Outcome.CONFIGURATION)

    try:
        client = genai.Client(
            api_key=settings.gemini_api_key.get_secret_value(),
            vertexai=False,
            http_options=types.HttpOptions(retry_options=types.HttpRetryOptions(attempts=1)),
        )
    except Exception:
        raise ProviderError(Outcome.CONFIGURATION) from None

    with client:
        async with client.aio as async_client:
            yield GeminiProvider(async_client, settings)
