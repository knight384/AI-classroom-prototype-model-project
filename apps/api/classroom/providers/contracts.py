from enum import StrEnum
from typing import Annotated, Protocol

from pydantic import BaseModel, ConfigDict, Field

ModelIdentifier = Annotated[str, Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,149}$")]


class GenerationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True, frozen=True)

    prompt: str = Field(min_length=1, repr=False)
    system_instruction: str | None = Field(default=None, repr=False)
    model: ModelIdentifier | None = None
    temperature: float | None = Field(default=None, ge=0, le=2)
    max_output_tokens: int | None = Field(default=None, ge=1, le=65536)
    timeout_seconds: float | None = Field(default=None, gt=0, le=120)


class TokenUsage(BaseModel):
    input_tokens: int | None = None
    output_tokens: int | None = None
    thinking_tokens: int | None = None
    total_tokens: int | None = None


class Outcome(StrEnum):
    SUCCESS = "success"
    CONFIGURATION = "configuration"
    AUTHENTICATION = "authentication"
    PERMISSION = "permission"
    INVALID_MODEL = "invalid_model"
    INVALID_REQUEST = "invalid_request"
    INVALID_SCHEMA = "invalid_schema"
    RATE_LIMIT = "rate_limit"
    QUOTA_EXHAUSTED = "quota_exhausted"
    UNAVAILABLE = "unavailable"
    NETWORK = "network"
    TIMEOUT = "timeout"
    INVALID_JSON = "invalid_json"
    SCHEMA_VALIDATION = "schema_validation"
    EMPTY_RESPONSE = "empty_response"
    REFUSAL = "refusal"
    INCOMPLETE_RESPONSE = "incomplete_response"
    CANCELLED = "cancelled"
    PROVIDER_ERROR = "provider_error"


class RequestMetadata(BaseModel):
    provider: str
    model: str
    request_id: str
    duration_seconds: float
    retry_count: int
    outcome: Outcome
    usage: TokenUsage | None = None


class GenerationResult[T](BaseModel):
    value: T = Field(repr=False)
    metadata: RequestMetadata


class ProviderError(Exception):
    def __init__(self, outcome: Outcome, metadata: RequestMetadata | None = None) -> None:
        self.outcome = outcome
        self.metadata = metadata
        super().__init__(f"LLM request failed ({outcome.value}).")


class LLMProvider(Protocol):
    async def generate_text(self, request: GenerationRequest) -> GenerationResult[str]: ...

    async def generate_structured[T: BaseModel](
        self, request: GenerationRequest, response_model: type[T]
    ) -> GenerationResult[T]: ...
