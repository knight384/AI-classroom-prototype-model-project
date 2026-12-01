"""Synthetic reference checks and opt-in Gemini review artifacts."""

import argparse
import asyncio
import json
from dataclasses import asdict, dataclass
from uuid import UUID

from pydantic import BaseModel, ValidationError

from classroom.adaptive.catalog import MVP_CURRICULUM
from classroom.agents.classmate import ClassmateAgent
from classroom.agents.contracts import AgentOutputError
from classroom.agents.quiz_master import QuizMasterAgent
from classroom.agents.teacher import TeacherAgent
from classroom.agents.tracker import TrackerAgent
from classroom.config import Settings
from classroom.domain.assessment import (
    InternalQuiz,
    LearnerQuestion,
    OptionId,
    QuizAnswerKey,
    QuizOption,
    QuizQuestion,
    StudentAnswer,
    grade_quiz,
    reused_retest,
)
from classroom.domain.lesson import (
    AdaptiveRecall,
    PreviousMisconception,
    RecallCandidate,
    StudentLearningContext,
)
from classroom.providers.contracts import (
    GenerationRequest,
    GenerationResult,
    LLMProvider,
    Outcome,
    ProviderError,
    RequestMetadata,
)
from classroom.providers.factory import open_provider


@dataclass(frozen=True)
class Reference:
    concept: str
    stem: str
    options: tuple[str, str, str, str]
    key: OptionId
    reasoning: str


REFERENCES = (
    Reference(
        "current",
        "Six coulombs cross a point in three seconds. What is the current?",
        ("18 A", "2 A", "0.5 A", "3 A"),
        OptionId.B,
        "I = Q/t = 6/3 = 2 A.",
    ),
    Reference(
        "voltage",
        "Twelve joules are transferred per three coulombs. Find the voltage.",
        ("4 V", "36 V", "0.25 V", "12 V"),
        OptionId.A,
        "V = W/Q = 12/3 = 4 V.",
    ),
    Reference(
        "resistance",
        "A component draws 2 A with 8 V across it. Find V/I.",
        ("16 Ω", "2 Ω", "4 Ω", "0.25 Ω"),
        OptionId.C,
        "R = V/I = 8/2 = 4 Ω.",
    ),
    Reference(
        "ohms-law",
        "An ohmic 3 Ω resistor carries 2 A at constant temperature. Find V.",
        ("1.5 V", "5 V", "9 V", "6 V"),
        OptionId.D,
        "V = IR = 2 × 3 = 6 V.",
    ),
    Reference(
        "electric-power",
        "A device operates at 6 V and draws 2 A. Find its power.",
        ("3 W", "8 W", "12 W", "36 W"),
        OptionId.C,
        "P = VI = 6 × 2 = 12 W.",
    ),
    Reference(
        "current",
        "In a steady single-loop circuit, what happens to current across a resistor?",
        ("It halves", "It stays the same", "It stops", "It doubles"),
        OptionId.B,
        "A resistor transfers energy; it does not consume charge.",
    ),
    Reference(
        "ohms-law",
        "Which assumption fails for a filament whose temperature changes?",
        (
            "Charge has a unit",
            "Voltage can be measured",
            "Power is energy per time",
            "Resistance is constant",
        ),
        OptionId.D,
        "Heating can change resistance; a constant R is not justified.",
    ),
    Reference(
        "current",
        "A lamp draws a steady 4 A. How much charge crosses a lead in 5 seconds?",
        ("0.8 C", "9 C", "20 C", "1.25 C"),
        OptionId.C,
        "Q = It = 4 × 5 = 20 C.",
    ),
)


def reference_summary() -> dict:
    power, _, _ = MVP_CURRICULUM.topic("electric-power")
    reflection, _, _ = MVP_CURRICULUM.topic("light-reflection")
    original, retest = REFERENCES[0], REFERENCES[-1]
    questions = tuple(
        QuizQuestion(
            learner=LearnerQuestion(
                id=UUID(int=index),
                concept_id=case.concept,
                stem=case.stem,
                options=tuple(
                    QuizOption(id=key, text=text)
                    for key, text in zip(OptionId, case.options, strict=True)
                ),
            ),
            answer_key=QuizAnswerKey(correct_option_id=case.key),
        )
        for index, case in enumerate(REFERENCES, 1)
    )
    for item, case in zip(questions, REFERENCES, strict=True):
        quiz = InternalQuiz(topic_id=power.id, questions=(item,))
        score = grade_quiz(
            quiz, (StudentAnswer(question_id=item.learner.id, selected_option_id=case.key),)
        )
        if score.correct_count != 1 or case.concept not in {item.id for item in power.concepts}:
            raise ValueError("Reference fixture and catalog disagree")
    return {
        "mode": "offline_reference",
        "fixtures": [asdict(case) for case in REFERENCES],
        "retest_is_structurally_fresh": not reused_retest(
            retest.stem, retest.options, original.stem, original.options
        ),
        "reflection_is_unrelated": original.concept
        not in {item.id for item in reflection.concepts},
        "educational_review": "manual_review_required",
    }


class BudgetedProvider:
    """Reserve output allowance before awaiting, including parallel calls and corrections."""

    def __init__(self, provider: LLMProvider, requests: int, tokens: int, per_request: int):
        self.provider = provider
        self.requests = requests
        self.tokens = tokens
        self.per_request = per_request
        self.dispatched = 0
        self.reserved = 0
        self.metadata: list[RequestMetadata] = []

    def reserve(self, request: GenerationRequest) -> GenerationRequest:
        cap = min(self.per_request, request.max_output_tokens or self.per_request)
        if self.dispatched >= self.requests or self.reserved + cap > self.tokens:
            raise ProviderError(Outcome.QUOTA_EXHAUSTED)
        self.dispatched += 1
        self.reserved += cap
        return request.model_copy(update={"max_output_tokens": cap})

    async def _record[T](self, pending) -> GenerationResult[T]:
        try:
            result = await pending
        except ProviderError as exc:
            if exc.metadata:
                self.metadata.append(exc.metadata)
            raise
        self.metadata.append(result.metadata)
        return result

    async def generate_text(self, request: GenerationRequest) -> GenerationResult[str]:
        return await self._record(self.provider.generate_text(self.reserve(request)))

    async def generate_structured[T: BaseModel](
        self, request: GenerationRequest, response_model: type[T]
    ) -> GenerationResult[T]:
        return await self._record(
            self.provider.generate_structured(self.reserve(request), response_model)
        )


async def live_evaluation(settings: Settings, requests: int, tokens: int) -> dict:
    topic, *_ = MVP_CURRICULUM.topic("electric-power")
    note = PreviousMisconception(
        concept_id="current", note="May invert Q/t when calculating current."
    )
    source = REFERENCES[0]
    target = RecallCandidate(
        observation_id=UUID(int=1),
        misconception=note,
        original_stem=source.stem,
        original_options=source.options,
    )
    context = StudentLearningContext(
        topic=topic,
        previous_misconceptions=(note,),
        adaptive_recall=AdaptiveRecall(
            memory_epoch=0,
            catalog_version=MVP_CURRICULUM.version,
            policy_version="evaluation-1",
            observation_ids=(target.observation_id,),
            primary_target=target,
        ),
    )
    async with open_provider(settings.model_copy(update={"llm_max_retries": 0})) as raw:
        provider = BudgetedProvider(raw, requests, tokens, settings.llm_max_output_tokens)
        teacher = TeacherAgent(provider)
        tracker = TrackerAgent(provider)
        output = {}
        failure = None
        try:
            explanation = (await teacher.explain(context)).value
            output["lesson"] = explanation.model_dump(mode="json")
            quiz_result, classmate_result = await asyncio.gather(
                QuizMasterAgent(provider).generate(context, explanation),
                ClassmateAgent(provider).generate(topic, explanation),
                return_exceptions=True,
            )
            if isinstance(quiz_result, BaseException):
                raise quiz_result
            if isinstance(classmate_result, BaseException):
                raise classmate_result
            quiz, doubts = quiz_result.value, classmate_result.value
            output["quiz_for_reviewer"] = quiz.model_dump(mode="json")
            output["doubts"] = [item.model_dump(mode="json") for item in doubts]
            responses = (await teacher.answer_doubts(topic, explanation, doubts)).value
            output["doubt_responses"] = [item.model_dump(mode="json") for item in responses]
            answers = tuple(
                StudentAnswer(
                    question_id=item.learner.id,
                    selected_option_id=next(
                        key for key in OptionId if key != item.answer_key.correct_option_id
                    ),
                )
                for item in quiz.questions
            )
            assessment = await tracker.assess(quiz, answers)
            output["synthetic_assessment"] = assessment.model_dump(mode="json")
        except ProviderError as exc:
            failure = exc.outcome.value
        except AgentOutputError:
            failure = "invalid_agent_output"
        return {
            "mode": "live",
            "configured_provider": settings.llm_provider,
            "configured_model": settings.gemini_model,
            "dispatched": provider.dispatched,
            "reserved_output_tokens": provider.reserved,
            "reported_requests": [item.model_dump(mode="json") for item in provider.metadata],
            "failure": failure,
            "artifacts": output,
            "educational_review": "manual_review_required",
        }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument(
        "--max-requests", type=int, default=8, choices=range(1, 17), metavar="1..16"
    )
    parser.add_argument("--max-output-tokens", type=int, default=4096, metavar="1..16384")
    args = parser.parse_args()
    if not 1 <= args.max_output_tokens <= 16384:
        parser.error("output token budget must be between 1 and 16384")
    if not args.live:
        print(json.dumps(reference_summary(), indent=2))
        return
    try:
        settings = Settings()
    except ValidationError:
        raise SystemExit("Invalid classroom settings.") from None
    if settings.gemini_api_key is None:
        raise SystemExit("Blocked: configure GEMINI_API_KEY for opt-in live evaluation.")
    try:
        summary = asyncio.run(live_evaluation(settings, args.max_requests, args.max_output_tokens))
    except ProviderError as exc:
        raise SystemExit(
            f"Live evaluation failed during provider setup ({exc.outcome.value})."
        ) from None
    print(json.dumps(summary, indent=2))
    if summary["failure"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
