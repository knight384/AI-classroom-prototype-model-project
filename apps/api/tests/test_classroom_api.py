import asyncio
import json
from contextlib import asynccontextmanager
from datetime import timedelta
from uuid import UUID, uuid4

import httpx
from langgraph.checkpoint.memory import InMemorySaver
from sqlalchemy import update
from test_adaptive import power_quiz as power_quiz
from test_auth import ORIGIN
from test_auth import signer as signer
from test_persistence import business_db as business_db
from test_persistence import run_case
from workflow_support import WorkflowProvider

from classroom.config import Settings
from classroom.http.main import create_app
from classroom.job_contracts import JobState
from classroom.providers.contracts import Outcome, ProviderError
from classroom.runtime import open_admitted_classroom
from classroom.storage.database import open_business_database
from classroom.storage.jobs import JobRepository
from classroom.storage.models import Job, Learner, Quiz
from classroom.storage.repository import now
from classroom.visual_contracts import Text, VisualStep
from classroom.worker import Worker
from classroom.workflow.engine import _thread_config


def test_signed_api_worker_lifecycle(business_db, quiz_payload, power_quiz, signer):
    key, sign = signer

    class SyntheticProvider(WorkflowProvider):
        fail_feedback = False

        async def generate_structured(self, request, response_model):
            if response_model.__name__ == "GeneratedCards":
                assert set(json.loads(request.prompt)) == {"count", "excerpts"}
                excerpts = json.loads(request.prompt)["excerpts"]
                assert list(excerpts) == ["1"]
                excerpt = excerpts["1"]
                card_prompt = "Which rule connects voltage and current?"
                if isinstance(excerpt, dict) and "evidence_type" in excerpt:
                    assert excerpt["selected_answer"] != excerpt["correct_answer"]
                    if excerpt["evidence_type"] == "verified incorrect answer":
                        assert "tentative_inference" not in excerpt
                        card_prompt = "Which answer corrects the recorded mistake?"
                    else:
                        assert excerpt["tentative_inference"]
                        card_prompt = "Which practice question explores the possible misconception?"
                return self.response(
                    response_model.model_validate(
                        {
                            "cards": [
                                {
                                    "content": {
                                        "kind": "question",
                                        "prompt": card_prompt,
                                        "answer": "Ohm's law.",
                                    },
                                    "evidence": 1,
                                }
                            ],
                        }
                    )
                )
            if response_model.__name__ == "GeneratedVisual":
                assert set(json.loads(request.prompt)) == {"explanation"}
                return self.response(
                    response_model(
                        title="Lesson visual",
                        steps=(
                            VisualStep(
                                title="Review",
                                description="Reviewed lesson context.",
                                blocks=(Text(text="Voltage is potential difference."),),
                            ),
                        ),
                    )
                )
            if response_model.__name__ == "GeneratedNote":
                inputs = json.loads(request.prompt)
                assert "explanation" in inputs and "score" not in inputs
                return self.response(
                    response_model(
                        title="Lesson review",
                        summary=inputs["explanation"][:500],
                        definitions=(),
                        formulas=(),
                        examples=(),
                        mistakes=(),
                        revision_questions=(),
                    )
                )
            if self.fail_feedback and response_model.__name__ == "ObservationBatch":
                raise ProviderError(Outcome.TIMEOUT)
            return await super().generate_structured(request, response_model)

    async def run():
        owner, other = uuid4(), uuid4()
        options = Settings(
            supabase_url=ORIGIN,
            classroom_signing_key="12" * 32,
            database_url=business_db[1].render_as_string(hide_password=False),
        )
        from classroom.auth import SupabaseVerifier

        provider = SyntheticProvider(quiz_payload)

        @asynccontextmanager
        async def note_provider():
            yield provider

        saver = InMemorySaver()
        async with (
            httpx.AsyncClient(
                transport=httpx.MockTransport(lambda _: httpx.Response(200, json={"keys": [key]}))
            ) as jwks,
            open_business_database(business_db[1]) as sessions,
            open_admitted_classroom(business_db[1], saver, provider) as (engine, probe),
        ):
            await engine.bootstrap_synthetic(owner)
            app = create_app(
                options, verifier=SupabaseVerifier(options, jwks), tutor_provider=note_provider
            )
            async with (
                app.router.lifespan_context(app),
                httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=app), base_url="http://test"
                ) as client,
            ):

                async def send(method, path, *, user=owner, token=None, command=None, body=None):
                    headers = {"Authorization": "Bearer " + (token or sign(sub=str(user)))}
                    if command:
                        headers["Idempotency-Key"] = command
                    return await client.request(method, path, headers=headers, json=body)

                assert (await client.get("/health/live")).status_code == 200
                assert (await client.get("/health/ready")).status_code == 200
                assert (await client.get("/v1/topics")).status_code == 401
                assert (await send("GET", "/v1/topics", token="invalid")).status_code == 401
                topics = await send("GET", "/v1/topics")
                assert {item["id"] for item in topics.json()} >= {"ohms-law", "electric-power"}
                assert topics.headers["cache-control"] == "private, no-store"
                assert (
                    await send("POST", "/v1/lessons", command="bad", body={"topic_id": "unknown"})
                ).status_code == 422
                forged = await send(
                    "POST",
                    "/v1/lessons",
                    command="forge",
                    body={"topic_id": "ohms-law", "owner_id": str(other)},
                )
                assert forged.status_code == 422 and str(other) not in forged.text
                create = {"topic_id": "ohms-law"}
                ack = await send("POST", "/v1/lessons", command="new", body=create)
                assert ack.status_code == 202
                path = ack.headers["location"]
                first_id = ack.json()["lesson_id"]
                assert (
                    await send("POST", "/v1/lessons", command="new", body=create)
                ).json() == ack.json()
                conflicting = await send(
                    "POST", "/v1/lessons", command="new", body={"topic_id": "electric-power"}
                )
                assert conflicting.status_code == 409
                assert (await send("GET", path)).json()["status"] == "queued"
                assert not provider.calls
                assert (await send("GET", path, user=other)).status_code == 404
                assert (await client.get("/health/queue")).status_code == 200
                async with sessions.begin() as session:
                    await session.execute(
                        update(Job)
                        .where(Job.lesson_id == UUID(first_id))
                        .values(
                            scheduled_at=now() - timedelta(seconds=options.worker_lease_seconds + 1)
                        )
                    )
                assert (await client.get("/health/queue")).status_code == 503
                assert (await client.get("/health/ready")).status_code == 200
                assert (await send("GET", path)).json()["status"] == "queued"
                jobs = JobRepository(sessions)
                worker = Worker(jobs, engine, options, probe, note_provider)
                lease = await jobs.claim(worker.identity, 60)
                assert (await send("GET", path)).json()["status"] == "generating"
                assert (await client.get("/health/queue")).status_code == 200
                await worker.execute(lease)

                view = (await send("GET", path)).json()
                assert view["status"] == "awaiting_answers"
                assert "correct_choice" not in str(view) and "answer_key" not in str(view)
                gate = view["gate_token"]
                assert (await send("GET", path)).json()["gate_token"] == gate
                past = now() - timedelta(seconds=1)
                async with sessions.begin() as session:
                    quiz = await session.get(Quiz, UUID(first_id))
                    original_expiry = quiz.gate_expires_at
                    gate_id = quiz.gate_id
                    quiz.gate_expires_at = past
                expired_gate = app.state.classroom_reads.signer.gate(
                    owner, UUID(first_id), gate_id, past
                )
                ids = [question["question_id"] for question in view["content"]["questions"]]
                payload = {
                    "gate_token": gate,
                    "answers": [
                        {"question_id": question, "choice": choice}
                        for question, choice in zip(ids, "DBC", strict=True)
                    ],
                }
                changed = {**payload, "gate_token": gate[:-1] + ("0" if gate[-1] != "0" else "1")}
                submit_path = path + "/submission"
                assert (await send("GET", path)).json()["action"] == "start_new_lesson"
                expired = await send(
                    "POST",
                    submit_path,
                    command="expired",
                    body={**payload, "gate_token": expired_gate},
                )
                assert expired.status_code == 409 and expired.json()["code"] == "gate_expired"
                async with sessions.begin() as session:
                    quiz = await session.get(Quiz, UUID(first_id))
                    quiz.gate_expires_at = original_expiry
                assert (await send("POST", submit_path, command="changed", body=changed)).json()[
                    "code"
                ] == "invalid_gate"
                assert (
                    await send("POST", submit_path, command="foreign", body=payload, user=other)
                ).status_code == 404
                duplicate = {**payload, "answers": [payload["answers"][0]] * 3}
                assert (
                    await send("POST", submit_path, command="dup", body=duplicate)
                ).status_code == 422
                alternative = {
                    **payload,
                    "answers": [
                        {"question_id": question, "choice": choice}
                        for question, choice in zip(ids, "CBC", strict=True)
                    ],
                }
                responses = await asyncio.gather(
                    send("POST", submit_path, command="score-a", body=payload),
                    send("POST", submit_path, command="score-b", body=alternative),
                )
                assert sorted(result.status_code for result in responses) == [202, 409]
                winning = 0 if responses[0].status_code == 202 else 1
                scoring = (await send("GET", path)).json()
                assert scoring["status"] == "scoring"
                assert "correct_choice" not in str(scoring)
                async with sessions.begin() as session:
                    await session.execute(
                        update(Quiz).values(gate_expires_at=now() - timedelta(seconds=1))
                    )
                winning_key = ("score-a", "score-b")[winning]
                winning_body = (payload, alternative)[winning]
                replay = await send("POST", submit_path, command=winning_key, body=winning_body)
                assert replay.json() == responses[winning].json()
                await worker.execute(await jobs.claim(worker.identity, 60))
                outcome = (await send("GET", path)).json()
                assert outcome["status"] == "completed"
                assert len(outcome["score"]["questions"]) == 3
                assert "correct_choice" in outcome["score"]["questions"][0]
                generated_note = await send(
                    "POST",
                    "/v1/study/notes",
                    command="finished-lesson-note",
                    body={"kind": "lesson", "lesson": first_id},
                )
                assert generated_note.status_code == 200, generated_note.text
                assert generated_note.json()["title"] == "Lesson review"
                visual_body = {"kind": "lesson", "lesson": first_id}
                visual_path = "/v1/study/visual-jobs"
                forbidden = await send(
                    "POST",
                    visual_path,
                    user=other,
                    command="foreign-visual",
                    body=visual_body,
                )
                assert forbidden.status_code == 404
                visual = await send("POST", visual_path, command="lesson-visual", body=visual_body)
                assert visual.status_code == 202, visual.text
                visual_id = visual.json()["id"]
                assert visual.json()["state"] == "queued"
                await worker.execute(await jobs.claim(worker.identity, 60))
                assert (await send("GET", visual_path + "/" + visual_id)).json()[
                    "state"
                ] == "succeeded"
                saved = await send("GET", "/v1/study/saved-visuals/" + visual_id)
                assert saved.json()["source"] == visual_body
                assert saved.json()["title"] == "Lesson visual"

                deck = (
                    await send(
                        "POST",
                        "/v1/study/decks",
                        command="lesson-cards",
                        body={"title": "Revision"},
                    )
                ).json()
                deck_path = "/v1/study/decks/" + deck["id"]
                batch_path = deck_path + "/card-jobs"
                queued = await send(
                    "POST", batch_path, command="lesson-card-job", body={"source": visual_body}
                )
                assert queued.status_code == 202, queued.text
                await worker.execute(await jobs.claim(worker.identity, 60))
                batch = (await send("GET", batch_path)).json()[0]
                assert batch["state"] == "succeeded" and batch["source"] == visual_body
                assert (await send("GET", deck_path + "/cards")).json() == []
                review_path = batch_path + "/" + batch["id"] + "/drafts/0/accept"
                accepted_card = await send("POST", review_path, body=batch["cards"][0]["content"])
                assert accepted_card.status_code == 200
                assert accepted_card.json()["provenance"] == {
                    "citation": None,
                    "source_kind": "lesson",
                    "source_id": first_id,
                    "evidence": 1,
                }

                wrong = next(
                    item for item in outcome["score"]["questions"] if not item["is_correct"]
                )
                correct = next(item for item in outcome["score"]["questions"] if item["is_correct"])
                assert wrong["possible_misconception"]
                for kind in ("mistake", "misconception"):
                    source = {"kind": kind, "lesson": first_id, "question": wrong["question_id"]}
                    command = f"{kind}-card-job"
                    body = {"source": source, "count": 1}
                    assert (
                        await send("POST", batch_path, command=command, body=body, user=other)
                    ).status_code == 404
                    assert (
                        await send(
                            "POST",
                            batch_path,
                            command=command + "-correct",
                            body={**body, "source": {**source, "question": correct["question_id"]}},
                        )
                    ).status_code == 404
                    queued = await send("POST", batch_path, command=command, body=body)
                    assert queued.status_code == 202, queued.text
                    assert (await send("POST", batch_path, command=command, body=body)).json()[
                        "id"
                    ] == queued.json()["id"]
                    await worker.execute(await jobs.claim(worker.identity, 60))
                    evidence_batch = next(
                        row
                        for row in (await send("GET", batch_path)).json()
                        if row["source"] == source
                    )
                    assert evidence_batch["state"] == "succeeded"
                    draft = evidence_batch["cards"][0]
                    assert draft["state"] == "draft" and draft["evidence"] == 1
                    accept_path = batch_path + "/" + evidence_batch["id"] + "/drafts/0/accept"
                    accepted = await send("POST", accept_path, body=draft["content"])
                    assert accepted.status_code == 200, accepted.text
                    assert accepted.json()["provenance"]["source_kind"] == kind
                    assert accepted.json()["provenance"]["source_id"] == wrong["question_id"]
                    replay = await send("POST", accept_path, body=draft["content"])
                    assert replay.json()["id"] == accepted.json()["id"]
                goal_path = "/v1/study/exam-goals"
                goal = {
                    "title": "Physics review",
                    "exam_date": (now().date() + timedelta(days=15)).isoformat(),
                    "timezone": "Asia/Calcutta",
                    "topics": ["ohms-law", "electric-power"],
                    "priority_topics": ["ohms-law"],
                    "study_days": [0, 2, 4],
                    "daily_minutes": 60,
                }
                for invalid_goal in (
                    {**goal, "topics": ["unreviewed"]},
                    {**goal, "priority_topics": ["electric-circuits"]},
                    {**goal, "study_days": [0, 0]},
                    {**goal, "daily_minutes": 5},
                    {**goal, "timezone": "Asia/Invalid"},
                    {**goal, "exam_date": "2000-01-01"},
                ):
                    response = await send(
                        "POST", goal_path, command="invalid-goal", body=invalid_goal
                    )
                    assert response.status_code == 422
                first_goal = await send("POST", goal_path, command="first-goal", body=goal)
                assert first_goal.status_code == 201, first_goal.text
                saved_goal = first_goal.json()
                assert (
                    await send("POST", goal_path, command="first-goal", body=goal)
                ).json() == saved_goal
                assert (await send("GET", goal_path, user=other)).json() == []
                plan_path = goal_path + "/" + saved_goal["id"] + "/plan"
                assert (await send("GET", plan_path, user=other)).status_code == 404
                first_plan = await send("GET", plan_path)
                assert first_plan.status_code == 200, first_plan.text
                detail = first_plan.json()
                assert detail["goal_revision"] == 1 and detail["available_minutes"] > 0
                assert any(
                    task["kind"] == "remedial" and task["topic"] == "ohms-law"
                    for day in detail["days"]
                    for task in day["activities"]
                )
                assert (await send("GET", plan_path)).json() == detail
                checklist_path = goal_path + "/" + saved_goal["id"] + "/checklist"
                assert (await send("GET", checklist_path)).json()["checklist"] is None
                assert (await send("GET", checklist_path, user=other)).status_code == 404
                assert (
                    await send("POST", checklist_path, user=other, body={"revision": 1})
                ).status_code == 404
                checklist = await send("POST", checklist_path, body={"revision": 1})
                assert checklist.status_code == 200, checklist.text
                active = checklist.json()
                assert (await send("POST", checklist_path, body={"revision": 1})).json() == active
                mark = {"checklist_id": active["checklist_id"], "revision": 1, "state": "done"}
                task_path = checklist_path + "/" + active["tasks"][0]["id"]
                other_task = checklist_path + "/" + active["tasks"][1]["id"]
                assert (
                    await send("POST", task_path + "/complete", user=other, body=mark)
                ).status_code == 404
                changes = await asyncio.gather(
                    send("POST", task_path + "/complete", body=mark),
                    send("POST", other_task + "/complete", body=mark),
                )
                assert sorted(response.status_code for response in changes) == [200, 409]
                active = (await send("GET", checklist_path)).json()["checklist"]
                assert active["revision"] == 2
                assert sum(task["completed_at"] is not None for task in active["tasks"]) == 1
                move = {
                    "checklist_id": active["checklist_id"],
                    "revision": 2,
                    "day": goal["exam_date"],
                }
                assert (
                    await send("POST", other_task + "/move", user=other, body=move)
                ).status_code == 404
                assert (await send("POST", other_task + "/move", body=move)).status_code == 409
                edit_goal = goal_path + "/" + saved_goal["id"] + "/edit"
                assert (
                    await send("POST", edit_goal, user=other, body={"goal": goal, "revision": 1})
                ).status_code == 404
                revisions = await asyncio.gather(
                    send(
                        "POST",
                        edit_goal,
                        body={"goal": {**goal, "daily_minutes": 90}, "revision": 1},
                    ),
                    send(
                        "POST",
                        edit_goal,
                        body={"goal": {**goal, "daily_minutes": 45}, "revision": 1},
                    ),
                )
                assert sorted(response.status_code for response in revisions) == [200, 409]
                assert (await send("GET", checklist_path)).json()["checklist"] is None
                remove_goal = edit_goal.removesuffix("edit") + "remove"
                assert (
                    await send("POST", remove_goal, user=other, body={"revision": 2})
                ).status_code == 404
                assert (await send("POST", remove_goal, body={"revision": 1})).status_code == 409
                assert (await send("POST", remove_goal, body={"revision": 2})).status_code == 204
                assert (await send("GET", goal_path)).json() == []
                assert (
                    await send("POST", goal_path, command="first-goal", body=goal)
                ).status_code == 404
                provider.quiz = power_quiz
                related = await send(
                    "POST", "/v1/lessons", command="related", body={"topic_id": "electric-power"}
                )
                related_path = related.headers["location"]
                history = (await send("GET", "/v1/lessons?limit=1")).json()
                cursor = history["next_cursor"]
                assert (
                    cursor
                    and (
                        await send("GET", "/v1/lessons?limit=1&cursor=" + cursor, user=other)
                    ).status_code
                    == 422
                )
                assert (await send("GET", "/v1/lessons?cursor=bad")).status_code == 422
                assert (await send("GET", "/v1/lessons?limit=1&cursor=" + cursor)).json()["items"][
                    0
                ]["lesson_id"] == first_id
                await worker.execute(await jobs.claim(worker.identity, 60))
                related_view = (await send("GET", related_path)).json()
                assert related_view["content"]["includes_targeted_retest"] is True
                related_answers = [
                    {"question_id": item["question_id"], "choice": choice}
                    for item, choice in zip(
                        related_view["content"]["questions"], "ADC", strict=True
                    )
                ]
                cross = await send(
                    "POST",
                    related_path + "/submission",
                    command="cross-gate",
                    body={"gate_token": gate, "answers": related_answers},
                )
                assert cross.status_code == 409 and cross.json()["code"] == "invalid_gate"
                provider.fail_feedback = True
                accepted = await send(
                    "POST",
                    related_path + "/submission",
                    command="related-score",
                    body={"gate_token": related_view["gate_token"], "answers": related_answers},
                )
                assert accepted.status_code == 202
                await worker.execute(await jobs.claim(worker.identity, 60))
                related_result = (await send("GET", related_path)).json()
                assert related_result["status"] == "completed"
                assert related_result["score"]["correct_count"] == 2
                assert related_result["score"]["feedback_status"] == "unavailable"
                memory = await send("GET", "/v1/me/memory?limit=1")
                assert memory.status_code == 200 and "submission_id" not in memory.text
                manual = await send(
                    "POST",
                    deck_path + "/cards",
                    command="manual-card",
                    body={"kind": "question", "prompt": "A personal reminder", "answer": "Review."},
                )
                assert manual.status_code == 201, manual.text
                card = manual.json()
                review_path = deck_path + "/cards/" + card["id"] + "/review"
                queue_path = deck_path + "/review-queue?timezone=Asia%2FKolkata"
                summary_path = "/v1/study/decks/revision?timezone=Asia%2FKolkata"
                assert (await send("GET", summary_path, user=other)).json() == {
                    "decks": [],
                    "reviewed_today": 0,
                    "recall_estimate": None,
                    "estimated_cards": 0,
                    "history": [],
                }
                body = {"revision": card["revision"], "previous_review": None, "rating": "good"}
                for route in (queue_path, summary_path):
                    alias = await send("GET", route.replace("Kolkata", "Calcutta"))
                    assert alias.status_code == 200
                    assert alias.json() == (await send("GET", route)).json()
                    assert (
                        await send("GET", route.replace("Kolkata", "Invalid"))
                    ).status_code == 422
                assert (await send("GET", queue_path, user=other)).status_code == 404
                assert [
                    item
                    for item in (await send("GET", queue_path)).json()
                    if item["card"]["id"] == card["id"]
                ] == [
                    {
                        "card": card,
                        "review": None,
                        "due_day": None,
                        "due_now": True,
                    }
                ]
                reviews = await asyncio.gather(
                    send("POST", review_path, command="rate-a", body=body),
                    send("POST", review_path, command="rate-b", body=body),
                )
                assert sorted(response.status_code for response in reviews) == [201, 409]
                index = 0 if reviews[0].status_code == 201 else 1
                review = reviews[index].json()
                assert review["scheduler_version"] == "fsrs-6.3.4-defaults-v1"
                assert (
                    await send("POST", review_path, command=("rate-a", "rate-b")[index], body=body)
                ).json() == review
                assert (
                    await send(
                        "POST",
                        review_path,
                        command=("rate-a", "rate-b")[index],
                        body={**body, "rating": "easy"},
                    )
                ).status_code == 409
                assert (
                    await send("POST", review_path, command="foreign-review", body=body, user=other)
                ).status_code == 404
                queue = [
                    item
                    for item in (await send("GET", queue_path)).json()
                    if item["card"]["id"] == card["id"]
                ]
                assert queue[0]["review"] == review and queue[0]["due_now"] is False
                assert queue[0]["due_day"]
                estimate = (await send("GET", summary_path)).json()
                assert estimate["estimated_cards"] == 1
                assert 0 < estimate["recall_estimate"] <= 1
                edited = await send(
                    "POST",
                    review_path.removesuffix("/review") + "/edit",
                    command="edit-while-reviewed",
                    body={
                        "revision": card["revision"],
                        "content": {**card["content"], "answer": "Practice."},
                    },
                )
                assert edited.status_code == 200, edited.text
                summary = await send("GET", summary_path)
                assert summary.status_code == 200, summary.text
                assert summary.json() == {
                    "decks": [
                        {
                            "id": deck["id"],
                            "title": "Revision",
                            "new_cards": 4,
                            "due_now": 4,
                            "due_today": 0,
                            "overdue": 0,
                        }
                    ],
                    "reviewed_today": 1,
                    "recall_estimate": None,
                    "estimated_cards": 0,
                    "history": [
                        {"deck_title": "Revision", "current_revision": False, "review": review}
                    ],
                }
                assert [
                    item
                    for item in (await send("GET", queue_path)).json()
                    if item["card"]["id"] == card["id"]
                ] == [
                    {
                        "card": edited.json(),
                        "review": None,
                        "due_day": None,
                        "due_now": True,
                    }
                ]
                assert (
                    await send("POST", review_path, command="outdated-review", body=body)
                ).status_code == 409
                prior_lease = await send(
                    "POST",
                    batch_path,
                    command="mistake-before-clear",
                    body={
                        "source": {
                            "kind": "mistake",
                            "lesson": first_id,
                            "question": wrong["question_id"],
                        }
                    },
                )
                assert prior_lease.status_code == 202, prior_lease.text
                stale = await jobs.claim(worker.identity, 60)
                assert str(stale.job_id) == prior_lease.json()["id"]
                third = await send("POST", "/v1/lessons", command="new-before-clear", body=create)
                pending_path = third.headers["location"]
                fresh_goal = await send("POST", goal_path, command="memory-backed-goal", body=goal)
                assert fresh_goal.status_code == 201, fresh_goal.text
                fresh_checklist_path = goal_path + "/" + fresh_goal.json()["id"] + "/checklist"
                assert (
                    await send("POST", fresh_checklist_path, body={"revision": 1})
                ).status_code == 200
                clear = await send("DELETE", "/v1/me/memory", command="clear")
                assert clear.status_code == 202
                assert (await send("GET", fresh_checklist_path)).json()["checklist"] is None
                assert (await send("GET", goal_path)).json() == [fresh_goal.json()]
                assert (await send("GET", deck_path + "/cards")).json() == [edited.json()]
                await worker.execute(stale)
                assert (await send("GET", batch_path)).json() == []
                stale_source = {
                    "kind": "mistake",
                    "lesson": first_id,
                    "question": wrong["question_id"],
                }
                assert (
                    await send(
                        "POST",
                        batch_path,
                        command="mistake-after-clear",
                        body={"source": stale_source},
                    )
                ).status_code == 404
                assert (
                    await send("DELETE", "/v1/me/memory", command="clear")
                ).json() == clear.json()
                assert (await send("GET", pending_path)).json()["status"] == "expired"
                assert (await send("GET", "/v1/me/memory")).json()["items"] == []
                operation_path = clear.headers["location"]
                assert (await send("GET", operation_path, user=other)).status_code == 404
                assert (await send("GET", operation_path)).json()["status"] == "pending"
                await worker.execute(await jobs.claim(worker.identity, 60))
                await worker.execute(await jobs.claim(worker.identity, 60))
                assert (await send("GET", operation_path)).json()["status"] == "complete"
                async with sessions.begin() as session:
                    await session.execute(
                        update(Learner).where(Learner.id == other).values(account_status="inactive")
                    )
                assert (await send("GET", "/v1/lessons", user=other)).status_code == 403

    run_case(business_db, run)


def test_retry_rate_and_checkpoint_loss(business_db, quiz_payload, signer):
    public, sign = signer

    async def run():
        from classroom.auth import SupabaseVerifier

        owner = uuid4()
        options = Settings(
            supabase_url=ORIGIN,
            classroom_signing_key="23" * 32,
            classroom_command_limit=4,
            database_url=business_db[1].render_as_string(hide_password=False),
        )
        saver = InMemorySaver()
        async with (
            httpx.AsyncClient(
                transport=httpx.MockTransport(
                    lambda _: httpx.Response(200, json={"keys": [public]})
                )
            ) as jwks,
            open_business_database(business_db[1]) as sessions,
            open_admitted_classroom(business_db[1], saver, WorkflowProvider(quiz_payload)) as (
                engine,
                probe,
            ),
        ):
            await engine.bootstrap_synthetic(owner)
            app = create_app(options, verifier=SupabaseVerifier(options, jwks))
            async with (
                app.router.lifespan_context(app),
                httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=app),
                    base_url="http://test",
                    headers={"Authorization": "Bearer " + sign(sub=str(owner))},
                ) as client,
            ):
                created = await client.post(
                    "/v1/lessons",
                    json={"topic_id": "ohms-law"},
                    headers={"Idempotency-Key": "prepare"},
                )
                path = created.headers["location"]
                async with sessions.begin() as session:
                    await session.execute(
                        update(Job).values(state=JobState.FAILED, failure="attempts_exhausted")
                    )
                assert (await client.get(path)).json()["retry_allowed"] is True
                retry = await client.post(path + "/retry", headers={"Idempotency-Key": "retry"})
                assert retry.status_code == 202
                assert (
                    await client.post(path + "/retry", headers={"Idempotency-Key": "retry"})
                ).json() == retry.json()
                jobs = JobRepository(sessions)
                worker = Worker(jobs, engine, options, probe)
                await worker.execute(await jobs.claim(worker.identity, 60))
                view = (await client.get(path)).json()
                body = {
                    "gate_token": view["gate_token"],
                    "answers": [
                        {"question_id": item["question_id"], "choice": "D"}
                        for item in view["content"]["questions"]
                    ],
                }
                accepted = await client.post(
                    path + "/submission", headers={"Idempotency-Key": "score"}, json=body
                )
                assert accepted.status_code == 202
                lease = await jobs.claim(worker.identity, 60)
                await saver.adelete_thread(
                    _thread_config(lease.lesson_id)["configurable"]["thread_id"]
                )
                await worker.execute(lease)
                failed = (await client.get(path)).json()
                assert failed["reason"] == "recovery_required" and failed["retry_allowed"] is False
                assert failed["score"]["total_count"] == 3 and "questions" not in failed["score"]
                blocked = await client.post(path + "/retry", headers={"Idempotency-Key": "unsafe"})
                assert blocked.status_code == 409 and blocked.json()["code"] == "recovery_required"
                assert (
                    await client.delete("/v1/me/memory", headers={"Idempotency-Key": "fourth"})
                ).status_code == 202
                limited = await client.delete("/v1/me/memory", headers={"Idempotency-Key": "over"})
                assert limited.status_code == 429 and limited.headers["retry-after"] == "60"

    run_case(business_db, run)


def test_database_outage_keeps_liveness(tmp_path):
    async def run():
        options = Settings(
            supabase_url=ORIGIN,
            classroom_signing_key="12" * 32,
            database_url=f"sqlite+aiosqlite:///{tmp_path.as_posix()}/missing/data.sqlite",
        )
        app = create_app(options)
        async with (
            app.router.lifespan_context(app),
            httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://test"
            ) as client,
        ):
            assert app.state.verifier and app.state.classroom_reads
            assert (await client.get("/health/live")).status_code == 200
            for route in ("ready", "queue"):
                response = await client.get("/health/" + route)
                assert response.status_code == 503
                assert "sqlite" not in response.text

    asyncio.run(run())
