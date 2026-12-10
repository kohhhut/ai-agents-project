"""Stage: the human approval gate (week 8), written for the application.

Exactly one step is gated: submitting a case, the only step that changes
something outside the system. Everything before it (memory, routing,
extraction) only reads, so a wrong result there costs a wrong answer that
the gate still stands in front of; gating those as well would train the
approver to click through.

    request_approval(payload, unattended) -> {"verdict", "by", "arguments"}

Attended: the run pauses at a LangGraph interrupt() in a one-node graph,
checkpointed in artifacts/approvals.sqlite under the case id, and returns
{"verdict": "pending"}; nothing is submitted. A person decides from a second
process:

    python -m app.graph list
    python -m app.graph resume <case_id> approve|reject|edit [json-arguments]
    python -m app.graph expire [seconds]   # timeout sweep, default 24 h

Unattended (batch, week 10): nobody is coming, so the timeout default is
returned immediately: "timeout", which means NOT submitted, held for a
person. Week 8 rule kept: above the interrupt, read only.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from typing import Any, TypedDict

from project.trace import repo_root

DB = repo_root() / "artifacts" / "approvals.sqlite"
SUBMITTED = repo_root() / "artifacts" / "submitted_cases.jsonl"
APPROVAL_TIMEOUT_S = 24 * 3600
TIMEOUT_DEFAULT = {"verdict": "timeout", "by": "system:approval-timeout",
                   "arguments": {}}


class GateState(TypedDict):
    payload: dict
    decision: dict


def _submit(state: GateState) -> dict:
    from langgraph.types import interrupt
    # Read only above this line: the node re-runs from here on resume.
    decision = interrupt(state["payload"])
    verdict = decision.get("verdict")
    if verdict in ("approve", "edit"):
        arguments = (decision.get("arguments") if verdict == "edit"
                     else None) or state["payload"]["arguments"]
        with SUBMITTED.open("a", encoding="utf-8") as fh:   # below: once
            fh.write(json.dumps({
                "case_id": state["payload"]["case_id"], "verdict": verdict,
                "by": decision.get("by"), "arguments": arguments,
                "at": datetime.now(timezone.utc).isoformat(
                    timespec="seconds")}, ensure_ascii=False) + "\n")
    return {"decision": decision}


def _graph(saver):
    from langgraph.graph import END, START, StateGraph
    g = StateGraph(GateState)
    g.add_node("submit", _submit)
    g.add_edge(START, "submit")
    g.add_edge("submit", END)
    return g.compile(checkpointer=saver)


def _saver():
    from langgraph.checkpoint.sqlite import SqliteSaver
    DB.parent.mkdir(parents=True, exist_ok=True)
    return SqliteSaver.from_conn_string(str(DB))


def request_approval(payload: dict, unattended: bool = False) -> dict:
    if unattended:
        return dict(TIMEOUT_DEFAULT, by="system:unattended-timeout-default")
    cfg = {"configurable": {"thread_id": payload["case_id"]}}
    with _saver() as saver:
        graph = _graph(saver)
        if graph.get_state(cfg).next:
            return {"verdict": "pending", "by": "already awaiting a person",
                    "arguments": {}}
        graph.invoke({"payload": payload, "decision": {}}, cfg)
    return {"verdict": "pending", "by": "awaiting a person "
            f"(python -m app.graph resume {payload['case_id']} approve)",
            "arguments": {}}


def resume(case_id: str, decision: dict) -> dict:
    from langgraph.types import Command
    cfg = {"configurable": {"thread_id": case_id}}
    with _saver() as saver:
        graph = _graph(saver)
        if not graph.get_state(cfg).next:
            raise SystemExit(f"nothing is waiting for approval under {case_id}")
        out = graph.invoke(Command(resume=decision), cfg)
    return out["decision"]


def pending() -> list[tuple[str, str]]:
    """(case_id, paused_at) for every run paused at the gate."""
    if not DB.exists():
        return []
    import sqlite3
    with sqlite3.connect(DB) as con:
        threads = [r[0] for r in con.execute(
            "select distinct thread_id from checkpoints")]
    out = []
    with _saver() as saver:
        graph = _graph(saver)
        for t in threads:
            snap = graph.get_state({"configurable": {"thread_id": t}})
            if snap.next:
                out.append((t, snap.created_at))
    return out


def _main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "list"
    if cmd == "list":
        for case_id, at in pending():
            print(f"{case_id}  paused at {at}")
        return 0
    if cmd == "resume":
        case_id, verdict = argv[1], argv[2]
        decision: dict[str, Any] = {"verdict": verdict, "by": "cli-approver"}
        if verdict == "edit":
            decision["arguments"] = json.loads(argv[3])
        print(resume(case_id, decision))
        return 0
    if cmd == "expire":
        timeout = float(argv[1]) if len(argv) > 1 else APPROVAL_TIMEOUT_S
        now = datetime.now(timezone.utc)
        for case_id, at in pending():
            waited = (now - datetime.fromisoformat(at)).total_seconds()
            if waited >= timeout:
                print(case_id, "EXPIRED ->", resume(case_id, TIMEOUT_DEFAULT))
            else:
                print(case_id, f"waiting ({waited:.0f} s of {timeout:.0f} s)")
        return 0
    raise SystemExit("usage: python -m app.graph list|resume|expire")


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
