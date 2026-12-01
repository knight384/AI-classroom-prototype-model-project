"""Interactive, persistent SQLite demonstration for synthetic learners only."""

import argparse
import asyncio
from pathlib import Path
from uuid import UUID, uuid4

from pydantic import ValidationError
from sqlalchemy.engine import make_url

from classroom.adaptive.catalog import MVP_CURRICULUM
from classroom.application import ApplicationError, ClassroomApplication
from classroom.config import Settings
from classroom.domain.assessment import OptionId, StudentAnswer
from classroom.providers.contracts import ProviderError
from classroom.providers.factory import open_provider
from classroom.runtime import open_classroom_application
from classroom.workflow.checkpoints import open_sqlite_checkpoints


async def play(app: ClassroomApplication, learner: UUID, topic: str, lesson_id: UUID, resume: bool):
    print(f"Lesson: {lesson_id}", flush=True)
    if resume:
        lesson = await app.reconcile(learner, lesson_id)
    else:
        lesson = await app.start_lesson(learner, topic, lesson_id=lesson_id)
    print(f"Status: {lesson.status}")
    if lesson.failure:
        print(f"Lesson failed ({lesson.failure.category}).")
        return False
    if lesson.explanation:
        print(lesson.explanation.text)
    responses = {item.doubt_id: item.answer for item in lesson.doubt_responses}
    for doubt in lesson.doubts:
        print(doubt.text)
        print(responses.get(doubt.id, "Response unavailable."))
    if lesson.adaptation:
        print(f"Personalized: {lesson.adaptation.personalized}")
        print(f"Targeted retest: {lesson.adaptation.includes_targeted_retest}")
    availability = await app.assessment_availability(learner, lesson_id)
    if availability.state == "ready" and lesson.quiz:
        answers = []
        for question in lesson.quiz.questions:
            print(question.stem)
            for option in question.options:
                print(f"  {option.id}: {option.text}")
            while True:
                selected = input("Choose A, B, C or D: ").strip().upper()
                if selected in OptionId:
                    break
                print("Enter one option letter.")
            answers.append(
                StudentAnswer(question_id=question.id, selected_option_id=OptionId(selected))
            )
        result = await app.submit_answers(learner, lesson_id, tuple(answers))
    elif availability.state == "completed":
        result = await app.get_result(learner, lesson_id)
    else:
        print(f"Assessment: {availability.state}")
        return False
    print(f"Score: {result.score.correct_count}/{result.score.total_count}")
    print(f"Feedback: {result.feedback_status}")
    for item in result.feedback:
        print(f"Possible misconception: {item.possible_misconception}")
        print(f"Correction: {item.correction}")
    if result.retest:
        print(f"Prior observation resolved: {result.retest.observation_resolved}")
    for item in await app.memory(learner):
        print(f"{item.concept_id} ({item.status}): {item.tentative_note}")
    return True


async def run(settings: Settings, args: argparse.Namespace) -> None:
    url = make_url(settings.database_url)
    if (
        url.get_backend_name() != "sqlite"
        or not url.database
        or url.database == ":memory:"
        or url.query
    ):
        raise SystemExit("Configure a file-backed SQLite DATABASE_URL for the demo.")
    database = Path(url.database)
    if not database.is_file():
        raise SystemExit("Initialize the demo database with alembic upgrade head.")
    checkpoints = args.checkpoints or database.with_suffix(".checkpoints.sqlite")
    if checkpoints.resolve() == database.resolve() or (
        checkpoints.exists() and checkpoints.samefile(database)
    ):
        raise SystemExit("Choose a separate SQLite file for checkpoints.")
    learner = args.learner or uuid4()
    async with (
        open_provider(settings) as provider,
        open_sqlite_checkpoints(checkpoints) as saver,
        open_classroom_application(url, saver, provider) as app,
    ):
        if not args.lesson:
            await app.bootstrap_synthetic(learner)
        print(f"Synthetic learner: {learner}", flush=True)
        completed = await play(app, learner, args.topic, args.lesson or uuid4(), bool(args.lesson))
        if completed and args.next_topic:
            completed = await play(app, learner, args.next_topic, uuid4(), False)
        if not completed:
            raise SystemExit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    topics = [item.id for item in MVP_CURRICULUM.topics]
    parser.add_argument("--learner", type=UUID)
    parser.add_argument("--lesson", type=UUID)
    parser.add_argument("--topic", choices=topics, default="ohms-law")
    parser.add_argument("--next-topic", choices=topics)
    parser.add_argument("--checkpoints", type=Path)
    args = parser.parse_args()
    if args.lesson and not args.learner:
        parser.error("--lesson requires the original --learner UUID")
    try:
        settings = Settings()
    except ValidationError:
        raise SystemExit("Invalid classroom settings.") from None
    if settings.gemini_api_key is None:
        raise SystemExit("Blocked: configure GEMINI_API_KEY for the synthetic classroom demo.")
    try:
        asyncio.run(run(settings, args))
    except ApplicationError as exc:
        raise SystemExit(f"Classroom operation failed ({exc.code}).") from None
    except ProviderError as exc:
        raise SystemExit(f"Provider failed ({exc.outcome.value}).") from None
    except (EOFError, KeyboardInterrupt):
        raise SystemExit(
            "Demo stopped. Reopen the saved lesson using its learner and lesson UUIDs."
        ) from None


if __name__ == "__main__":
    main()
