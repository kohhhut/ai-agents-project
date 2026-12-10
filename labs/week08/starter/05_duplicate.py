"""Checkpoint 2, last item: a side effect ABOVE the interrupt.

    python 05_duplicate.py start
    python 05_duplicate.py resume

The gated node is wrapped so that, before it reaches interrupt(), it appends
one line to artifacts/week08_outbox.log (standing in for "write the case
file" or "send the email"). Then the outbox is compared with the recorded
state. This wrapper exists only for this demonstration; graph.submit itself
stays read-only above the interrupt.
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone

import graph as g
from faults import FaultPlan
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from project.trace import repo_root, write_json

DB = repo_root() / "artifacts" / "week08_duplicate.sqlite"
OUTBOX = repo_root() / "artifacts" / "week08_outbox.log"
CASE = "RB-2026-0099"
_original_submit = g.submit


def submit_with_write_above(state):
    with OUTBOX.open("a", encoding="utf-8") as fh:      # the write ABOVE
        fh.write(f"{datetime.now(timezone.utc).isoformat()} wrote case "
                 f"file for {state['case_id']}\n")
    return _original_submit(state)                     # interrupt is inside


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else "start"
    cfg = {"configurable": {"thread_id": CASE}}
    if mode == "start":
        DB.unlink(missing_ok=True)
        OUTBOX.unlink(missing_ok=True)
    g.submit = submit_with_write_above
    with SqliteSaver.from_conn_string(str(DB)) as saver:
        graph = g.build(FaultPlan.parse(""), saver)
        if mode == "start":
            graph.invoke(g.initial(CASE, "parking vignette"), cfg)
            print("  paused; outbox lines so far:",
                  len(OUTBOX.read_text().splitlines()))
            return 0
        out = graph.invoke(Command(resume={"verdict": "approve",
                                           "by": "a.muller"}), cfg)
        lines = OUTBOX.read_text().splitlines()
        state_fx = out.get("side_effects", [])
        print(f"  outbox lines (what happened):   {len(lines)}")
        for line in lines:
            print(f"    {line}")
        print(f"  state side_effects (recorded): {state_fx}")
        write_json("artifacts/week08_duplicate.json", {
            "outbox_lines": lines, "state_side_effects": state_fx,
            "write_executed": len(lines),
            "write_in_state": sum("wrote case file" in x for x in state_fx)})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
