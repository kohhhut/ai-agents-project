"""Week 6 measurements for DECISIONS entries 3 and 4. Not a course starter.

    python 04_memory_measure.py

Part A, what k costs. One fixed question, with the top-k recalled facts
pasted into the prompt, k in {0, 1, 3, 5, 10}. Input tokens are the model's
own count (Ollama prompt_eval_count via the usage field), not an estimate.
Then the store is filled to 400 facts and search is timed.

Part B, memory off against memory on. A resident asks about a repair. The
agent must answer with the flat and what is broken.
  memory off: no tools; it has to ask the resident, who is simulated by a
              fixed script that answers one question per turn.
  memory on:  a `recall` tool over a store seeded with the facts a previous
              conversation would have written.
Turns = resident messages until the agent answers. Tokens = all model calls.

Runs on a temporary store, so artifacts/memory_store.json is not touched.
Writes artifacts/week06_memory.json.
"""

from __future__ import annotations

import json
import random
import statistics
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from pydantic_ai import Agent

from memory import MemoryStore

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from project.models import LARGE, pydantic_ai_model  # noqa: E402

MODEL = pydantic_ai_model(LARGE)
SETTINGS = {"temperature": 0.0}
REPEATS = 3
SUBJECT = "A. Muller"

SEED = [  # what a previous conversation would have written
    ("repair", "Heater in flat 3B is broken, reported by the resident."),
    ("contact", "Prefers to be contacted by email, not phone."),
    ("address", "Lives in flat 3B, Rue des Lilas 12."),
    ("repair", "Technician visit for the heater booked for 14 December."),
    ("preference", "Available on weekday mornings only."),
]
QUESTION = "Hi, it's A. Muller. Any news about my repair?"


def seeded_store() -> MemoryStore:
    store = MemoryStore(path=Path(tempfile.mkdtemp()) / "store.json")
    for kind, text in SEED:
        store.write(SUBJECT, kind, text)
    store.write("B. Okafor", "repair", "Heater in flat 7A is broken.")
    return store


# ---------------------------------------------------------------- Part A

def part_a() -> dict:
    store = seeded_store()
    for i in range(20):   # enough same-subject facts for k = 10
        store.write(SUBJECT, "note", f"Repair note {i}: heater checked, part ordered.")
    agent = Agent(MODEL, system_prompt="Answer the resident in one sentence.")
    rows = []
    for k in (0, 1, 3, 5, 10):
        facts = store.search(SUBJECT, "repair heater", k=k)
        prompt = QUESTION if k == 0 else (
            "Remembered facts:\n" + "\n".join(facts) + "\n\n" + QUESTION)
        r = agent.run_sync(prompt, model_settings=SETTINGS)
        rows.append({"k": k, "facts_returned": len(facts),
                     "input_tokens": r.usage.input_tokens})
        print(f"  k={k:<3} facts={len(facts):<3} input_tokens={r.usage.input_tokens}")
    base = rows[0]["input_tokens"]
    for row in rows:
        row["added_tokens"] = row["input_tokens"] - base

    # 400 facts: 40 residents x 10 facts, A. Muller among them.
    big = MemoryStore(path=Path(tempfile.mkdtemp()) / "big.json")
    rng = random.Random(6)
    words = ["heater", "leak", "window", "door", "noise", "rent", "key",
             "boiler", "mould", "lift"]
    for r_ in range(40):
        subject = SUBJECT if r_ == 0 else f"Resident {r_:02d}"
        for _ in range(10):
            big.write(subject, "repair",
                      f"{rng.choice(words)} problem reported, {rng.choice(words)} checked")
    times = []
    for _ in range(200):
        t0 = time.perf_counter()
        hits = big.search(SUBJECT, "heater repair", k=3)
        times.append(time.perf_counter() - t0)
    file_kb = big.path.stat().st_size / 1024
    t0 = time.perf_counter()
    MemoryStore.load(big.path)
    load_ms = (time.perf_counter() - t0) * 1000
    print(f"  400 facts: search median {statistics.median(times)*1e6:.0f} us, "
          f"returned {len(hits)}, load {load_ms:.1f} ms, file {file_kb:.0f} KB")
    return {"rows": rows, "at_400": {
        "facts": len(big.facts), "search_median_us": round(statistics.median(times) * 1e6),
        "returned": len(hits), "load_ms": round(load_ms, 1),
        "file_kb": round(file_kb), "hits": hits}}


# ---------------------------------------------------------------- Part B

INSTRUCT = (
    "You are the housing service desk. A resident asks about a repair. "
    "Your final reply must start with 'ANSWER:' and state which flat and "
    "what is broken, plus any booked visit you know of. If you lack a "
    "detail, ask the resident ONE short question (no 'ANSWER:').")


def resident_reply(question: str) -> str:
    q = question.lower()
    if "flat" in q or "address" in q or "apartment" in q or "where" in q:
        return "Flat 3B."
    if "what" in q or "broken" in q or "issue" in q or "problem" in q or "repair" in q:
        return "The heater."
    return "I reported it last week, the heater in flat 3B."


def run_dialogue(memory_on: bool) -> dict:
    store = seeded_store()
    if memory_on:
        agent = Agent(MODEL, system_prompt=INSTRUCT + (
            " First call recall with the resident's name to see what is "
            "already known; ask only for what is missing."))

        @agent.tool_plain
        def recall(subject: str, query: str, k: int = 3) -> list[str]:
            """Up to k remembered facts about ONE resident; empty = nothing known."""
            return store.search(subject, query, k)
    else:
        agent = Agent(MODEL, system_prompt=INSTRUCT)

    history, tokens, calls, turns, msg = None, 0, 0, 1, QUESTION
    t0 = time.perf_counter()
    while True:
        r = agent.run_sync(msg, message_history=history, model_settings=SETTINGS)
        tokens += r.usage.total_tokens or 0
        calls += r.usage.requests
        history = r.all_messages()
        out = r.output.strip()
        if out.startswith("ANSWER:") or turns >= 6:
            break
        msg = resident_reply(out)
        turns += 1
    correct = out.startswith("ANSWER:") and "3b" in out.lower() and "heater" in out.lower()
    return {"memory_on": memory_on, "turns": turns, "tokens": tokens,
            "model_calls": calls, "seconds": round(time.perf_counter() - t0, 1),
            "correct": correct, "answer": out[:200]}


def part_b() -> list[dict]:
    runs = []
    for memory_on in (False, True):
        for i in range(REPEATS):
            run = run_dialogue(memory_on)
            runs.append(run)
            print(f"  memory {'on ' if memory_on else 'off'} #{i+1}: "
                  f"turns={run['turns']} tokens={run['tokens']} "
                  f"calls={run['model_calls']} correct={run['correct']}")
    return runs


def main() -> int:
    print("Part A, what k costs")
    a = part_a()
    print("Part B, memory off against memory on")
    b = part_b()
    out = ROOT / "artifacts" / "week06_memory.json"
    out.write_text(json.dumps({
        "date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model": LARGE.name, "temperature": SETTINGS["temperature"],
        "repeats": REPEATS, "k_cost": a, "memory_off_on": b}, indent=2),
        encoding="utf-8")
    print(f"saved {out.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
