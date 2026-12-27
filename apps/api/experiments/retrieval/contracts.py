"""Immutable inputs and privacy-minimal report types for E1."""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, StringConstraints, model_validator

type Alias = Annotated[str, StringConstraints(pattern=r"^[a-z0-9][a-z0-9_-]{0,63}$")]
type Count = Annotated[int, Field(ge=0)]
type Rate = Annotated[FiniteFloat, Field(ge=0, le=1)]
type Cutoff = Annotated[int, Field(ge=1, le=6)]


class Record(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        hide_input_in_errors=True,
        revalidate_instances="always",
    )


class Query(Record):
    case_id: Alias
    owner: Alias
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]
    documents: tuple[Alias, ...] = Field(max_length=5)

    @model_validator(mode="after")
    def unique(self) -> Self:
        if len(set(self.documents)) != len(self.documents):
            raise ValueError("Repeated document")
        return self


class Source(Record):
    document: Alias
    revision: Alias
    owner: Alias
    state: Literal["ready", "withdrawn", "pending"] = "ready"


class Passage(Record):
    document: Alias
    revision: Alias
    chunk: Alias
    page: int = Field(ge=1)
    offset: Count
    length: int = Field(ge=1, le=800)


class Judgment(Record):
    passage: Passage
    grade: int = Field(ge=0, le=3)
    group: Alias  # Interchangeable evidence shares one group and one grade.


class Case(Record):
    query: Query
    sources: tuple[Source, ...]
    judgments: tuple[Judgment, ...]
    expected: Literal["answer", "abstain", "deny"] = "answer"

    @model_validator(mode="after")
    def validate_catalog(self) -> Self:
        catalog = {s.document: s for s in self.sources}
        if len(catalog) != len(self.sources):
            raise ValueError("One current revision per document required")
        allowed = {
            s.document for s in self.sources if s.owner == self.query.owner and s.state == "ready"
        }
        selected = set(self.query.documents)
        if (selected <= allowed) == (self.expected == "deny"):
            raise ValueError("Expected policy contradicts source selection")
        groups = {}
        chunks = set()
        spans = set()
        for j in self.judgments:
            p = j.passage
            if p.document not in selected & allowed or catalog[p.document].revision != p.revision:
                raise ValueError("Ineligible judgment")
            key = (p.document, p.chunk)
            span = (p.document, p.page, p.offset, p.length)
            if key in chunks or span in spans or groups.setdefault(j.group, j.grade) != j.grade:
                raise ValueError("Ambiguous judgment")
            chunks.add(key)
            spans.add(span)
        if any(groups.values()) != (self.expected == "answer"):
            raise ValueError("Expected outcome contradicts relevance pool")
        return self


class Hit(Record):
    passage: Passage
    score: FiniteFloat


class Response(Record):
    hits: tuple[Hit, ...] = Field(default=(), max_length=6)
    denied: bool = False

    @model_validator(mode="after")
    def exclusive(self) -> Self:
        if self.denied and self.hits:
            raise ValueError("Denial cannot return evidence")
        return self


class Config(Record):
    cutoffs: tuple[Cutoff, ...] = Field(default=(1, 3, 6), min_length=1, max_length=6)
    relevance: Literal["binary", "graded"] = "graded"

    @model_validator(mode="after")
    def ordered(self) -> Self:
        if tuple(sorted(set(self.cutoffs))) != self.cutoffs:
            raise ValueError("Cutoffs must be strictly increasing")
        return self


class Metrics(Record):
    k: Cutoff
    precision: Rate
    recall: Rate
    reciprocal_rank: Rate
    hit: Rate
    dcg: Annotated[FiniteFloat, Field(ge=0)]
    ndcg: Rate
    average_precision: Rate


class Diagnostics(Record):
    unknown_source: Count = 0
    unauthorized: Count = 0
    withdrawn: Count = 0
    pending: Count = 0
    stale_revision: Count = 0
    unknown_chunk: Count = 0
    ambiguous: Count = 0
    duplicates: Count = 0
    returned: Count = 0
    invalid_sources: Count = 0


class Result(Record):
    case_id: Alias
    outcome: Literal[
        "ranked",
        "empty",
        "denied",
        "invalid",
        "error",
        "timeout",
        "unexpected_denial",
        "missing",
        "expected_denial",
    ]
    diagnostics: Diagnostics
    metrics: tuple[Metrics, ...]
    passed_policy: bool | None


class Summary(Record):
    cases: Count
    answerable: Count
    failures: Count
    empty_rate: Rate
    duplicate_rate: Rate | None
    diagnostics: Diagnostics
    macro: tuple[Metrics, ...]
    denial_accuracy: Rate | None
    abstention_accuracy: Rate | None


class Report(Record):
    schema_version: Literal["e1-v1"] = "e1-v1"
    adapter: Alias
    dataset_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    config: Config
    results: tuple[Result, ...]
    summary: Summary
    limitations: Literal["Synthetic identity judgments only. No answer or teaching evaluation."] = (
        "Synthetic identity judgments only. No answer or teaching evaluation."
    )
