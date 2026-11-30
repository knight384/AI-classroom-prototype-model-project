import asyncio
import json
from uuid import uuid4

import pytest
from pydantic import ValidationError

from classroom.agents.classmate import ClassmateAgent
from classroom.agents.contracts import AgentOutputError
from classroom.agents.quiz_master import QuizMasterAgent
from classroom.agents.teacher import TeacherAgent
from classroom.agents.tracker import TrackerAgent
from classroom.domain.assessment import InternalQuiz, StudentAnswer, SubmissionError
from classroom.domain.lesson import ClassmateDoubt, LearningTopic, StudentLearningContext
from classroom.providers.contracts import Outcome, ProviderError


def structured_data(provider, call=0):
    return json.loads(provider.generate_structured.await_args_list[call].args[0].prompt)


def context(topic, *notes):
    return StudentLearningContext(topic=topic, previous_misconceptions=notes)


def previous(concept):
    return {"concept_id": concept, "note": f"Possible confusion about {concept}."}


@pytest.mark.parametrize("with_notes", [False, True])
def test_teacher_explains_and_includes_only_relevant_notes(
    classroom_topic, fake_provider, with_notes
):
    provider = fake_provider("Use a battery as an example. V = I × R.")
    notes = (previous("current"), previous("plants")) if with_notes else ()
    reply = asyncio.run(TeacherAgent(provider).explain(context(classroom_topic, *notes)))
    request = provider.generate_text.await_args.args[0]
    assert "180 words" in request.system_instruction
    data = json.loads(request.prompt)
    assert data["previous_misconceptions"] == ([previous("current")] if with_notes else [])
    assert "Possible confusion" not in request.system_instruction
    assert reply.value.topic_id == classroom_topic.id
    assert reply.metadata.prompt_version == "1.0"


@pytest.mark.parametrize("text", ["", "   ", "a " * 181, "control\x00character"])
def test_teacher_invalid_explanation(classroom_topic, fake_provider, text):
    with pytest.raises(AgentOutputError):
        asyncio.run(TeacherAgent(fake_provider(text)).explain(context(classroom_topic)))


@pytest.mark.parametrize("title", [" ", "x" * 241, "\x00topic"])
def test_invalid_learning_topic(classroom_topic, title):
    with pytest.raises(ValidationError):
        LearningTopic(id="test", title=title, concepts=classroom_topic.concepts)


def test_duplicate_concept_ids(classroom_topic):
    with pytest.raises(ValidationError):
        LearningTopic(id="test", title="Test", concepts=(classroom_topic.concepts[0],) * 2)


@pytest.fixture
def doubts():
    return (
        ClassmateDoubt(id=uuid4(), text="Does resistance create charge?"),
        ClassmateDoubt(id=uuid4(), text="What changes when a wire gets hot?"),
    )


def test_teacher_maps_doubt_answers_by_index(classroom_topic, explanation, doubts, fake_provider):
    provider = fake_provider(
        {
            "answers": [
                {"index": 2, "answer": "Resistance can change with temperature."},
                {"index": 1, "answer": "Resistance does not create charge."},
            ]
        }
    )
    reply = asyncio.run(TeacherAgent(provider).answer_doubts(classroom_topic, explanation, doubts))
    assert [item.doubt_id for item in reply.value] == [item.id for item in doubts]
    assert "does not create" in reply.value[0].answer
    assert "false premise" in provider.generate_structured.await_args.args[0].system_instruction


@pytest.mark.parametrize(
    "answers, error",
    [
        ([{"index": 1, "answer": "Only one"}], AgentOutputError),
        ([{"index": 1, "answer": "First"}, {"index": 1, "answer": "Again"}], AgentOutputError),
        ([{"index": 1, "answer": "a " * 51}], ProviderError),
    ],
)
def test_teacher_rejects_invalid_doubt_output(
    classroom_topic, explanation, doubts, fake_provider, answers, error
):
    with pytest.raises(error):
        asyncio.run(
            TeacherAgent(fake_provider({"answers": answers})).answer_doubts(
                classroom_topic, explanation, doubts
            )
        )


def test_quiz_projection_retest_and_stable_ids(
    classroom_topic, explanation, quiz_payload, fake_provider
):
    provider = fake_provider(quiz_payload, quiz_payload)
    agent = QuizMasterAgent(provider)
    learning = context(classroom_topic, previous("plants"), previous("current"))
    first = asyncio.run(agent.generate(learning, explanation)).value
    second = asyncio.run(agent.generate(learning, explanation)).value
    assert first == second
    assert len(first.questions) == 3
    assert len({item.learner.id for item in first.questions}) == 3
    public = first.for_learner().model_dump(mode="json")
    for item in public["questions"]:
        assert set(item) == {"id", "stem", "concept_id", "options"}
        assert {option["id"] for option in item["options"]} == {"A", "B", "C", "D"}
    assert structured_data(provider)["retest"] == previous("current")
    assert first.questions[0].learner.concept_id == "current"


@pytest.mark.parametrize(
    "problem, error",
    [
        ("option-count", ProviderError),
        ("answer-key", ProviderError),
        ("duplicate-option", AgentOutputError),
        ("duplicate-stem", AgentOutputError),
        ("near-duplicate-stem", AgentOutputError),
        ("unknown-concept", AgentOutputError),
        ("wrong-count", AgentOutputError),
        ("wrong-retest", AgentOutputError),
        ("invalid-json", ProviderError),
    ],
)
def test_quiz_malformed_fails_after_one_correction(
    classroom_topic, explanation, quiz_payload, fake_provider, problem, error
):
    items = quiz_payload["questions"]
    match problem:
        case "option-count":
            items[0]["options"].pop()
        case "answer-key":
            items[0]["correct"] = "E"
        case "duplicate-option":
            items[0]["options"][1] = "IT DOUBLES."
        case "duplicate-stem":
            items[1]["stem"] = items[0]["stem"]
        case "near-duplicate-stem":
            items[1]["stem"] = items[0]["stem"].replace("doubles", "triples")
        case "unknown-concept":
            items[0]["concept_id"] = "plants"
        case "wrong-count":
            items.pop()
        case "wrong-retest":
            items[0]["concept_id"] = "voltage"
        case "invalid-json":
            quiz_payload = ProviderError(Outcome.INVALID_JSON)
    provider = fake_provider(quiz_payload, quiz_payload)
    with pytest.raises(error):
        asyncio.run(
            QuizMasterAgent(provider).generate(
                context(classroom_topic, previous("current")), explanation
            )
        )
    assert provider.generate_structured.await_count == 2
    assert structured_data(provider, 1)["correction_requested"] is True


def test_quiz_correction_recovers(classroom_topic, explanation, quiz_payload, fake_provider):
    provider = fake_provider({"questions": []}, quiz_payload)
    reply = asyncio.run(QuizMasterAgent(provider).generate(context(classroom_topic), explanation))
    assert reply.metadata.correction_attempts == 1
    assert len(reply.value.questions) == 3


def test_quiz_quality_gate_can_reject(classroom_topic, explanation, quiz_payload, fake_provider):
    provider = fake_provider(quiz_payload)
    with pytest.raises(AgentOutputError, match="quality gate"):
        asyncio.run(
            QuizMasterAgent(provider, quality_gate=lambda quiz: False).generate(
                context(classroom_topic), explanation
            )
        )
    assert provider.generate_structured.await_count == 1


def test_quiz_provider_failure_propagates_without_correction(
    classroom_topic, explanation, fake_provider
):
    provider = fake_provider(ProviderError(Outcome.AUTHENTICATION))
    with pytest.raises(ProviderError) as error:
        asyncio.run(QuizMasterAgent(provider).generate(context(classroom_topic), explanation))
    assert error.value.outcome == Outcome.AUTHENTICATION
    assert provider.generate_structured.await_count == 1


def test_classmate_receives_only_lesson_data(classroom_topic, explanation, fake_provider):
    provider = fake_provider({"doubts": ["Can wires heat up?", "What happens in a short circuit?"]})
    reply = asyncio.run(ClassmateAgent(provider).generate(classroom_topic, explanation))
    assert set(structured_data(provider)) == {"topic", "explanation", "count"}
    assert len(reply.value) == len({item.id for item in reply.value}) == 2


@pytest.mark.parametrize(
    "output,error",
    [
        ({"doubts": ["One question?"]}, AgentOutputError),
        ({"doubts": ["Can wires heat up?", "CAN WIRES HEAT UP!"]}, AgentOutputError),
        ({"doubts": [" ", "Question?"]}, ProviderError),
    ],
)
def test_classmate_rejects_invalid_output(
    classroom_topic, explanation, fake_provider, output, error
):
    with pytest.raises(error):
        asyncio.run(ClassmateAgent(fake_provider(output)).generate(classroom_topic, explanation))


def test_cross_topic_explanation_and_invalid_count(classroom_topic, explanation, fake_provider):
    provider = fake_provider()
    with pytest.raises(ValueError, match="different topic"):
        asyncio.run(
            ClassmateAgent(provider).generate(
                classroom_topic, explanation.model_copy(update={"topic_id": "different"})
            )
        )
    with pytest.raises(ValueError, match="count"):
        asyncio.run(ClassmateAgent(provider).generate(classroom_topic, explanation, count=0))
    provider.generate_structured.assert_not_awaited()


@pytest.fixture
def quiz(classroom_topic, explanation, quiz_payload, fake_provider):
    return asyncio.run(
        QuizMasterAgent(fake_provider(quiz_payload)).generate(context(classroom_topic), explanation)
    ).value


def answers_for(quiz, options):
    return tuple(
        StudentAnswer(question_id=item.learner.id, selected_option_id=option)
        for item, option in zip(quiz.questions, options, strict=True)
    )


@pytest.mark.parametrize(("options", "expected"), [("ABC", 3), ("DDD", 0), ("ADC", 2)])
def test_deterministic_grading_uses_no_provider(quiz, fake_provider, options, expected):
    provider = fake_provider()
    score = TrackerAgent(provider).grade(quiz, answers_for(quiz, options)[::-1])
    assert (score.correct_count, score.total_count) == (expected, 3)
    assert [row.question_id for row in score.results] == [
        item.learner.id for item in quiz.questions
    ]
    provider.generate_structured.assert_not_awaited()
    provider.generate_text.assert_not_awaited()


@pytest.mark.parametrize("problem", ["duplicate", "missing", "unknown"])
def test_invalid_submissions(quiz, fake_provider, problem):
    answers = answers_for(quiz, "ABC")
    invalid = {
        "duplicate": answers + answers[:1],
        "missing": answers[:2],
        "unknown": answers + (StudentAnswer(question_id=uuid4(), selected_option_id="A"),),
    }
    provider = fake_provider()
    with pytest.raises(SubmissionError):
        asyncio.run(TrackerAgent(provider).assess(quiz, invalid[problem]))
    provider.generate_structured.assert_not_awaited()


def test_invalid_answer_option_and_duplicate_quiz_id(quiz):
    with pytest.raises(ValidationError):
        StudentAnswer(question_id=quiz.questions[0].learner.id, selected_option_id="Z")
    with pytest.raises(ValidationError):
        InternalQuiz(topic_id=quiz.topic_id, questions=(quiz.questions[0],) * 2)


def test_all_correct_skips_misconceptions(quiz, fake_provider):
    provider = fake_provider()
    reply = asyncio.run(TrackerAgent(provider).assess(quiz, answers_for(quiz, "ABC")))
    assert reply.score.correct_count == 3
    assert reply.observations == ()
    assert reply.metadata is None
    provider.generate_structured.assert_not_awaited()


def observation(question_id):
    return {
        "question_id": str(question_id),
        "possible_misconception": "The relationship may have been reversed.",
        "correction": "Use the relationship between voltage, current and resistance.",
    }


def test_tracker_batches_wrong_answers_and_uses_grading_evidence(quiz, fake_provider):
    ids = [item.learner.id for item in quiz.questions]
    provider = fake_provider({"observations": [observation(ids[2]), observation(ids[0])]})
    reply = asyncio.run(TrackerAgent(provider).assess(quiz, answers_for(quiz, "DBD")))
    assert reply.score.correct_count == 1
    assert [row.evidence.question_id for row in reply.observations] == [ids[0], ids[2]]
    assert all(
        row.status == "inferred" and not row.evidence.is_correct for row in reply.observations
    )
    provider.generate_structured.assert_awaited_once()
    first = structured_data(provider)["incorrect"][0]
    assert first["chosen"]["id"] == "D"
    assert first["designated_correct"]["id"] == "A"
    assert first["question"] == quiz.questions[0].learner.stem
    assert first["concept_id"] == "current"


@pytest.mark.parametrize("problem", ["missing", "duplicate", "unknown", "over-limit"])
def test_tracker_rejects_missing_or_mismatched_observations(quiz, fake_provider, problem):
    ids = [item.learner.id for item in quiz.questions]
    output = {
        "missing": [observation(ids[0])],
        "duplicate": [observation(ids[0]), observation(ids[0])],
        "unknown": [observation(ids[0]), observation(uuid4())],
        "over-limit": [
            {**observation(ids[0]), "correction": "a " * 31},
            observation(ids[2]),
        ],
    }
    provider = fake_provider({"observations": output[problem]})
    with pytest.raises((AgentOutputError, ProviderError)):
        asyncio.run(TrackerAgent(provider).assess(quiz, answers_for(quiz, "DBD")))
    provider.generate_structured.assert_awaited_once()


def test_agent_cancellation_is_preserved(classroom_topic, explanation, fake_provider):
    provider = fake_provider()

    async def pending(*args):
        raise asyncio.CancelledError

    provider.generate_structured.side_effect = pending
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(ClassmateAgent(provider).generate(classroom_topic, explanation))
