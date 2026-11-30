"""Make two opt-in asynchronous Gemini calls with synthetic educational prompts."""

import asyncio
import json
import sys

from google import genai
from google.genai import errors, types
from pydantic import BaseModel, ConfigDict, Field

from classroom.config import Settings


class QuizFact(BaseModel):
    model_config = ConfigDict(extra="forbid")

    unit: str = Field(min_length=1, max_length=20)
    symbol: str = Field(min_length=1, max_length=5)


def usage(reply: types.GenerateContentResponse) -> dict:
    metadata = reply.usage_metadata
    return {
        "input": metadata.prompt_token_count if metadata else None,
        "output": metadata.candidates_token_count if metadata else None,
        "thinking": metadata.thoughts_token_count if metadata else None,
        "total": metadata.total_token_count if metadata else None,
    }


async def smoke(settings: Settings) -> dict:
    if settings.gemini_api_key is None:
        raise SystemExit("Blocked: configure GEMINI_API_KEY to run the live smoke test.")
    client = genai.Client(api_key=settings.gemini_api_key.get_secret_value())
    async with client.aio as api, asyncio.timeout(45):
        prose = await api.models.generate_content(
            model=settings.gemini_model,
            contents="Explain current in a simple circuit in one sentence.",
            config=types.GenerateContentConfig(max_output_tokens=512),
        )
        if not (prose.text or "").strip():
            raise ValueError("Text response was empty")
        structured = await api.models.generate_content(
            model=settings.gemini_model,
            contents="Give the SI unit name and symbol for electric current.",
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_json_schema=QuizFact.model_json_schema(),
                max_output_tokens=512,
            ),
        )
        fact = QuizFact.model_validate_json(structured.text or "")
        if fact.unit.casefold() != "ampere" or fact.symbol != "A":
            raise ValueError("Unexpected educational answer")
    counts = {"text": usage(prose), "json": usage(structured)}
    if any(call["total"] is None for call in counts.values()):
        raise ValueError("Provider did not report total token usage for both calls")
    return {"status": "passed", "usage": counts}


def main() -> None:
    try:
        print(json.dumps(asyncio.run(smoke(Settings()))))
    except errors.APIError as exc:
        sys.exit(f"Gemini request failed with provider status {exc.code}.")
    except Exception as exc:
        sys.exit(f"Gemini smoke failed ({type(exc).__name__}).")


if __name__ == "__main__":
    main()
