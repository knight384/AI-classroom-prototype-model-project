"""Isolated checkpoint feasibility experiment using synthetic data."""

import argparse
import asyncio
import json
import os
from collections.abc import Awaitable, Callable
from typing import TypedDict

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from classroom.db_runtime import run_database_task


class State(TypedDict, total=False):
    topic: str
    label: str
    left: str
    right: str
    joined: str
    answer: str


def build_graph(saver: BaseCheckpointSaver):
    # Each branch waits for proof that the other branch also started.
    started = {"left": asyncio.Event(), "right": asyncio.Event()}

    def branch(name: str, peer: str) -> Callable[[State], Awaitable[dict[str, str]]]:
        async def run(state: State) -> dict[str, str]:
            started[name].set()
            await asyncio.wait_for(started[peer].wait(), timeout=5)
            return {name: f"{state['label']}-{name}"}

        return run

    def label(state: State) -> State:
        return {"label": state["topic"].upper()}

    def join(state: State) -> State:
        return {"joined": f"{state['left']} + {state['right']}"}

    def ask(state: State) -> State:
        return {"answer": interrupt({"prompt": state["joined"]})}

    builder = StateGraph(State)
    builder.add_node("label", label)
    builder.add_node("left", branch("left", "right"))
    builder.add_node("right", branch("right", "left"))
    builder.add_node("join", join)
    builder.add_node("ask", ask)
    builder.add_edge(START, "label")
    builder.add_edge("label", "left")
    builder.add_edge("label", "right")
    builder.add_edge(["left", "right"], "join")
    builder.add_edge("join", "ask")
    builder.add_edge("ask", END)
    return builder.compile(checkpointer=saver)


async def exercise(saver: BaseCheckpointSaver, action: str, thread_id: str) -> dict:
    graph = build_graph(saver)
    config = {"configurable": {"thread_id": thread_id}}
    if action == "start":
        result = await graph.ainvoke({"topic": "circuits"}, config)
        pauses = result.get("__interrupt__", ())
        if len(pauses) != 1 or "answer" in result:
            raise RuntimeError("Expected exactly one pending interrupt")
        return {"prompt": pauses[0].value["prompt"]}
    if action == "delete":
        await saver.adelete_thread(thread_id)
        return {"deleted": True}
    snapshot = await graph.aget_state(config)
    if snapshot.next != ("ask",):
        raise RuntimeError("No pending quiz for this thread")
    result = await graph.ainvoke(Command(resume="B"), config)
    final = await graph.aget_state(config)
    if final.next or result.get("__interrupt__"):
        raise RuntimeError("Expected a terminal checkpoint")
    return {"joined": result["joined"], "answer": result["answer"]}


async def run(args: argparse.Namespace) -> dict:
    if args.backend == "postgres":
        dsn = os.environ.get("TEST_POSTGRES_DSN")
        if not dsn:
            raise SystemExit("Set TEST_POSTGRES_DSN to an isolated test database.")
        async with AsyncPostgresSaver.from_conn_string(dsn) as saver:
            if args.action == "start":
                await saver.setup()
            return await exercise(saver, args.action, args.thread)
    if not args.sqlite_path:
        raise SystemExit("--sqlite-path is required with SQLite.")
    async with AsyncSqliteSaver.from_conn_string(args.sqlite_path) as saver:
        return await exercise(saver, args.action, args.thread)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backend", choices=["sqlite", "postgres"])
    parser.add_argument("action", choices=["start", "resume", "delete"])
    parser.add_argument("thread")
    parser.add_argument("--sqlite-path")
    args = parser.parse_args()
    try:
        result = run_database_task(run(args), postgres=args.backend == "postgres")
        print(json.dumps(result))
    except Exception as exc:
        parser.exit(1, f"Checkpoint experiment failed ({type(exc).__name__}).\n")


if __name__ == "__main__":
    main()
