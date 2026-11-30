"""Synthetic provider and subprocess entry point for durable workflow tests."""

import argparse
import json
import os
from pathlib import Path
from uuid import UUID

from classroom.agents.classmate import ClassmateAgent
from classroom.agents.quiz_master import QuizMasterAgent
from classroom.agents.teacher import TeacherAgent
from classroom.agents.tracker import TrackerAgent
from classroom.db_runtime import run_database_task
from classroom.domain.assessment import StudentAnswer
from classroom.domain.lesson import StudentLearningContext
from classroom.providers.contracts import GenerationResult, Outcome, RequestMetadata
from classroom.workflow.checkpoints import (
    initialize_postgres_checkpoints,
    open_postgres_checkpoints,
    open_sqlite_checkpoints,
)
from classroom.workflow.engine import ClassroomEngine, _thread_config


class WorkflowProvider:
    def __init__(self, quiz: dict | None = None, *, reject_calls: bool = False):
        self.calls: list[str] = []
        self.requests: dict[str, dict] = {}
        self.quiz = quiz
        self.reject_calls = reject_calls

    def record(self, operation, request):
        if self.reject_calls:
            raise AssertionError("Durable replay unexpectedly called an agent")
        self.calls.append(operation)
        self.requests[operation] = json.loads(request.prompt)

    @staticmethod
    def response(value):
        return GenerationResult(
            value=value,
            metadata=RequestMetadata(
                provider="test",
                model="synthetic",
                request_id="workflow-test",
                duration_seconds=0,
                retry_count=0,
                outcome=Outcome.SUCCESS,
            ),
        )

    async def generate_text(self, request):
        self.record("teach", request)
        return self.response("Current flows in a closed circuit. At fixed resistance, V = I × R.")

    async def generate_structured(self, request, response_model):
        operation = response_model.__name__
        self.record(operation, request)
        data = self.requests[operation]
        if operation == "QuizDraft":
            output = self.quiz
        elif operation == "DoubtDraft":
            output = {"doubts": ["Can wires heat up?", "What happens in a short circuit?"]}
        elif operation == "DoubtAnswers":
            output = {
                "answers": [
                    {"index": 1, "answer": "Current can heat the wire."},
                    {"index": 2, "answer": "Current can become very large."},
                ]
            }
        elif operation == "ObservationBatch":
            output = {
                "observations": [
                    {
                        "question_id": row["question_id"],
                        "possible_misconception": "The relationship might have been reversed.",
                        "correction": "Use the circuit rule.",
                    }
                    for row in reversed(data["incorrect"])
                ]
            }
        else:
            raise AssertionError(operation)
        return self.response(response_model.model_validate_json(json.dumps(output), strict=True))


def create_engine(provider, saver, tracker=None):
    return ClassroomEngine(
        teacher=TeacherAgent(provider),
        quiz_master=QuizMasterAgent(provider),
        classmate=ClassmateAgent(provider),
        tracker=tracker or TrackerAgent(provider),
        saver=saver,
    )


def answers_for(lesson, choices="ABC"):
    return tuple(
        StudentAnswer(question_id=question.id, selected_option_id=choice)
        for question, choice in zip(lesson.quiz.questions, choices, strict=True)
    )


async def _durable_run(args):
    case = json.loads(args.case.read_text(encoding="utf-8"))
    dsn = os.environ["TEST_POSTGRES_DSN"] if args.backend == "postgres" else None
    if dsn and args.action == "start":
        await initialize_postgres_checkpoints(dsn)
    resources = open_postgres_checkpoints(dsn) if dsn else open_sqlite_checkpoints(args.checkpoint)
    async with resources as saver:
        engine = create_engine(
            WorkflowProvider(case["quiz"], reject_calls=args.action != "start"), saver
        )
        if args.action == "start":
            return (
                await engine.start_lesson(
                    StudentLearningContext.model_validate(case["context"]), lesson_id=args.lesson
                )
            ).model_dump(mode="json")
        if args.action == "delete":
            await saver.adelete_thread(_thread_config(args.lesson)["configurable"]["thread_id"])
            return {}
        paused = await engine.get_lesson(args.lesson)
        await engine.submit_answers(args.lesson, answers_for(paused))
        return (await engine.get_assessment(args.lesson)).model_dump(mode="json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("backend", choices=["sqlite", "postgres"])
    parser.add_argument("action", choices=["start", "resume", "delete"])
    parser.add_argument("lesson", type=UUID)
    parser.add_argument("case", type=Path)
    parser.add_argument("checkpoint", type=Path)
    args = parser.parse_args()
    print(json.dumps(run_database_task(_durable_run(args), postgres=args.backend == "postgres")))
