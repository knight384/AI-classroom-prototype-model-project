"""Serve disposable browser integration fixtures on loopback only."""

import asyncio
import json
import os
import secrets
from contextlib import asynccontextmanager
from pathlib import Path
from uuid import UUID

import httpx
import uvicorn
from alembic.command import upgrade
from alembic.config import Config
from conftest import quiz_payload
from pydantic import BaseModel
from test_adaptive import power_quiz
from workflow_support import WorkflowProvider

from classroom.admission import Admission, Budget, Lane
from classroom.auth import SupabaseVerifier
from classroom.config import Settings
from classroom.http.main import create_app
from classroom.providers.contracts import GenerationRequest, GenerationResult
from classroom.runtime import open_admitted_classroom
from classroom.storage.database import open_business_database
from classroom.storage.jobs import JobRepository
from classroom.worker import Worker
from classroom.workflow.checkpoints import open_sqlite_checkpoints


class BrowserProvider(WorkflowProvider):
    async def generate_structured[T: BaseModel](
        self, request: GenerationRequest, response_model: type[T]
    ) -> GenerationResult[T]:
        if response_model.__name__ == "QuizDraft":
            topic = json.loads(request.prompt)["topic"]
            self.quiz = (
                power_quiz.__wrapped__()
                if topic == "Electric power"
                else quiz_payload.__wrapped__()
            )
        if response_model.__name__ == "GeneratedCards":
            excerpts = json.loads(request.prompt)["excerpts"]
            assert excerpts and "correct_choice" not in json.dumps(excerpts)
            return self.response(
                response_model.model_validate(
                    {
                        "cards": [
                            {
                                "content": {
                                    "kind": "question",
                                    "prompt": "What does voltage measure?",
                                    "answer": "Potential difference.",
                                },
                                "evidence": 1,
                            },
                            {
                                "content": {
                                    "kind": "formula",
                                    "prompt": "State Ohm's law.",
                                    "answer": "V = I × R",
                                },
                                "evidence": 1,
                            },
                        ],
                    }
                )
            )
        if response_model.__name__ == "GeneratedVisual":
            excerpts = json.loads(request.prompt).get("excerpts", [])
            return self.response(
                response_model.model_validate(
                    {
                        "title": "Voltage visual",
                        "steps": [
                            {
                                "title": "Understand voltage",
                                "description": "Review potential difference.",
                                "blocks": [
                                    {
                                        "kind": "text",
                                        "text": "<script>inert visual fixture</script>",
                                    },
                                    {
                                        "kind": "physics",
                                        "vectors": [
                                            {
                                                "label": "Electric field",
                                                "start": [0, 0],
                                                "end": [3, 1],
                                            }
                                        ],
                                    },
                                    {
                                        "kind": "geometry",
                                        "vertices": [[0, 0], [3, 0], [3, 2]],
                                    },
                                ],
                            }
                        ],
                        "citations": [1] if excerpts else [],
                    }
                )
            )
        if response_model.__name__ == "GeneratedNote":
            excerpts = json.loads(request.prompt).get("excerpts", [])
            return self.response(
                response_model(
                    title="Circuit fundamentals",
                    summary="Voltage measures potential difference. <script>inert fixture</script>",
                    definitions=("Potential difference",),
                    formulas=("V = IR",),
                    examples=("A circuit with two resistors",),
                    mistakes=("Confusing units",),
                    revision_questions=("What does voltage measure?",),
                    citations=(1,) if excerpts else (),
                )
            )
        if response_model.__name__ == "GeneratedAnswer":
            from classroom.characters.teaching import MODES

            excerpts = json.loads(request.prompt)["excerpts"]
            answer = "Voltage is the potential difference between two points."
            if MODES["socratic"] in request.system_instruction:
                answer = "Which two points would you compare to measure voltage?"
            elif MODES["hint"] in request.system_instruction:
                answer = "Hint: consider the difference in potential, not an absolute value."
            elif MODES["example"] in request.system_instruction:
                answer = (
                    "Illustrative example: for points at 6 V and 2 V, "
                    "subtract their potentials. The difference is 6 V − 2 V = 4 V."
                )
            return self.response(
                response_model(
                    answer=answer,
                    citations=(1,) if excerpts else (),
                )
            )
        return await super().generate_structured(request, response_model)


async def serve(root: Path, port: int, settings: Settings) -> None:
    def jwks(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=json.loads((root / "jwks.json").read_text("utf-8")))

    async with (
        httpx.AsyncClient(transport=httpx.MockTransport(jwks)) as auth,
        open_business_database(settings.database_url) as sessions,
        open_sqlite_checkpoints(root / "graph.sqlite") as saver,
        open_admitted_classroom(settings.database_url, saver, BrowserProvider()) as (engine, probe),
    ):
        await engine.bootstrap_synthetic(UUID("96c289d7-76ef-4e17-aa2a-81260ec864eb"))
        stop = asyncio.Event()

        @asynccontextmanager
        async def tutor_provider():
            yield BrowserProvider()

        worker = Worker(JobRepository(sessions), engine, settings, probe, tutor_provider)
        admission = None
        if os.environ.get("BROWSER_ADMISSION_DRILL") == "1":
            budgets = {lane: Budget(60, 120, 240, 16) for lane in Lane}
            budgets[Lane.UPLOAD] = Budget(4, 1, 4, 2)
            admission = Admission(budgets)
        service = create_app(
            admission=admission,
            settings=settings,
            verifier=SupabaseVerifier(settings, auth),
            tutor_provider=tutor_provider,
        )
        server = uvicorn.Server(
            uvicorn.Config(service, host="127.0.0.1", port=port, access_log=False)
        )
        async with asyncio.TaskGroup() as tasks:
            tasks.create_task(worker.run(stop))
            try:
                await server.serve()
            finally:
                stop.set()


if __name__ == "__main__":
    root = Path(os.environ["BROWSER_INTEGRATION_DIR"]).resolve()
    database = root / "browser.sqlite"
    database.touch(exist_ok=False)
    os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///" + database.as_posix()
    settings = Settings(
        _env_file=None,
        worker_poll_seconds=0.15,
        supabase_url="https://auth.classroom.invalid",
        classroom_signing_key=secrets.token_hex(32),
    )
    upgrade(Config("alembic.ini"), "head")
    asyncio.run(serve(root, int(os.environ["BROWSER_API_PORT"]), settings))
