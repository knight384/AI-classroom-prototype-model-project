"""Exercise the production provider against Gemini with synthetic educational prompts."""

import asyncio
import json
import sys

from pydantic import BaseModel, Field, ValidationError

from classroom.config import Settings
from classroom.providers.contracts import GenerationRequest, ProviderError
from classroom.providers.factory import open_provider


class QuizFact(BaseModel):
    unit: str = Field(min_length=1, max_length=20)
    symbol: str = Field(min_length=1, max_length=5)


async def smoke(settings: Settings) -> dict:
    if settings.gemini_api_key is None:
        raise SystemExit("Blocked: configure GEMINI_API_KEY to run the live smoke test.")
    async with open_provider(settings) as provider:
        text = await provider.generate_text(
            GenerationRequest(
                system_instruction="Use plain language suitable for a physics learner.",
                prompt="Explain current in a simple circuit in one sentence.",
            )
        )
        structured = await provider.generate_structured(
            GenerationRequest(prompt="Give the SI unit name and symbol for electric current."),
            QuizFact,
        )
    if structured.value.unit.casefold() != "ampere" or structured.value.symbol != "A":
        raise ValueError("Unexpected educational answer")
    calls = {"text": text.metadata, "json": structured.metadata}
    if any(call.usage is None or call.usage.total_tokens is None for call in calls.values()):
        raise ValueError("Provider did not report total token usage for both calls")
    return {"status": "passed", "calls": {name: call.model_dump() for name, call in calls.items()}}


def main() -> None:
    try:
        print(json.dumps(asyncio.run(smoke(Settings()))))
    except ProviderError as exc:
        sys.exit(str(exc))
    except (ValidationError, ValueError):
        sys.exit("Gemini smoke failed validation.")


if __name__ == "__main__":
    main()
