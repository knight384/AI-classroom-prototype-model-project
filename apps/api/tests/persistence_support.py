"""Cross-process integration harness with synthetic educational data only."""

import argparse
import json
import os
from pathlib import Path
from uuid import UUID

from sqlalchemy.engine import make_url
from workflow_support import WorkflowProvider, answers_for, create_engine

from classroom.db_runtime import run_database_task
from classroom.domain.lesson import LearningTopic, StudentLearningContext
from classroom.storage.assessment import AssessmentRepository
from classroom.storage.catalog import CatalogRepository
from classroom.storage.database import open_business_database
from classroom.storage.memory import MemoryRepository
from classroom.storage.service import PersistentClassroom, StudentMemoryService
from classroom.workflow.checkpoints import (
    initialize_postgres_checkpoints,
    open_postgres_checkpoints,
    open_sqlite_checkpoints,
)


async def run(args):
    url = make_url(os.environ["PHASE2D_TEST_URL"])
    fixture = json.loads(args.case.read_text(encoding="utf-8"))
    owner, lesson_id = UUID(fixture["owner"]), UUID(fixture["lesson"])
    topic = LearningTopic.model_validate(fixture["topic"])
    postgres = args.backend == "postgres"
    if postgres:
        dsn = url.set(drivername="postgresql").render_as_string(hide_password=False)
        if args.stage == "accept":
            await initialize_postgres_checkpoints(dsn)
        checkpoints = open_postgres_checkpoints(dsn)
    else:
        checkpoints = open_sqlite_checkpoints(args.checkpoint)

    async with open_business_database(url) as sessions, checkpoints as saver:
        repository = AssessmentRepository(sessions)
        engine = create_engine(
            WorkflowProvider(fixture["quiz"], reject_calls=args.stage == "resume"), saver
        )
        memory = StudentMemoryService(MemoryRepository(sessions), engine)
        service = PersistentClassroom(repository, memory, engine)
        if args.stage == "accept":
            catalog = CatalogRepository(sessions)
            await catalog.create_learner(owner)
            await catalog.register_topic(topic, catalog_version="1")
            paused = await service.start_lesson(
                owner, StudentLearningContext(topic=topic), lesson_id=lesson_id
            )
            await repository.accept_submission(owner, lesson_id, answers_for(paused))
            result = await service.get_assessment(owner, lesson_id)
        else:
            result = await service.resume_accepted(owner, lesson_id)
        return result.model_dump(mode="json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("backend", choices=["sqlite", "postgres"])
    parser.add_argument("stage", choices=["accept", "resume"])
    parser.add_argument("case", type=Path)
    parser.add_argument("checkpoint", type=Path)
    args = parser.parse_args()
    print(json.dumps(run_database_task(run(args), postgres=args.backend == "postgres")))
