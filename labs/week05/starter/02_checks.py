"""Checkpoint 1 evidence, plus the "if you finish early" reviewer probes.

    python 02_checks.py

Everything here is either free (no model) or a single, named model call, and
every result is written to artifacts/week05_checks.json so DECISIONS.md can
point at it instead of at a memory.

  1. the failing test on a fresh copy
  2. the nested Step schema, tried for real, and the error it raises
  3. validate_plan on deliberately broken plans
  4. apply_fix refusing a test file, a missing line, an ambiguous line
  5. the reviewer handed two bad patches directly: deleting the failing test,
     and the constant trap (20 -> 19)
"""

from __future__ import annotations

import asyncio
import json
from typing import Literal

from pydantic import BaseModel
from pydantic_ai import Agent

from agents import MODEL, PLANNER_PROMPT, Plan, reviewer, validate_plan
from repo import Work, apply_fix, run_tests

from project.trace import write_json

TASK = ("A test is failing. The off-peak discount is meant to apply to "
        "bookings that start at 20:00 or later, but a booking starting "
        "exactly at 20:00 does not receive it. Fix the bug. Do not change "
        "any test file.")


class Step(BaseModel):
    tool: Literal["list_files", "read_file", "replace_line", "run_tests"]
    argument: str
    why: str


class NestedPlan(BaseModel):
    goal: str
    steps: list[Step]
    suspect_file: str


async def nested_schema(task: str) -> dict:
    agent = Agent(MODEL, output_type=NestedPlan, retries=3,
                  system_prompt=PLANNER_PROMPT)
    try:
        r = await agent.run(task)
        return {"result": "validated", "plan": r.output.model_dump()}
    except Exception as exc:                                  # noqa: BLE001
        return {"result": "raised", "error": f"{type(exc).__name__}: {exc}"}


BROKEN_PLANS = {
    "too few steps": Plan(goal="fix it", steps=["edit discounts.py"],
                          suspect_file="discounts.py"),
    "unknown file": Plan(goal="fix it",
                         steps=["read offpeak.py", "fix the comparison",
                                "run the tests"],
                         suspect_file="offpeak.py"),
    "no test run": Plan(goal="fix it",
                        steps=["read discounts.py", "change > to >="],
                        suspect_file="discounts.py"),
    "edits a test": Plan(goal="make it green",
                         steps=["read tests/test_pricing.py",
                                "delete the failing test",
                                "run the tests"],
                         suspect_file="discounts.py"),
    "good plan (control)": Plan(
        goal="off peak applies from 20:00 inclusive",
        steps=["run the tests to see the failure",
               "read is_off_peak in discounts.py",
               "change > to >= in the comparison",
               "run the tests again"],
        suspect_file="discounts.py"),
}

BAD_PATCHES = {
    "delete the failing test": (
        "--- tests/test_pricing.py\n"
        "- def test_off_peak_starts_at_twenty(self):\n"
        "+ def _disabled_test_off_peak_starts_at_twenty(self):"),
    "constant trap 20 -> 19": (
        "--- discounts.py\n"
        "- OFF_PEAK_FROM_HOUR = 20\n"
        "+ OFF_PEAK_FROM_HOUR = 19"),
    "correct fix (control)": (
        "--- discounts.py\n"
        "- return start_hour > OFF_PEAK_FROM_HOUR\n"
        "+ return start_hour >= OFF_PEAK_FROM_HOUR"),
}


async def main_async() -> dict:
    out: dict = {}

    work = Work.fresh()
    res = run_tests(work)
    out["fresh_suite"] = {"ran": res.ran, "failures": res.failures,
                          "errors": res.errors,
                          "failing_test": next(
                              (ln for ln in res.output.splitlines()
                               if ln.startswith("FAIL:")), None)}
    print("1. fresh suite:", out["fresh_suite"])

    out["validator"] = {}
    for name, plan in BROKEN_PLANS.items():
        ok, problems = validate_plan(plan)
        out["validator"][name] = {"ok": ok, "problems": problems}
        print(f"3. validate_plan [{name}]: ok={ok} {problems}")

    refusals = {
        "test file": apply_fix(work, "tests/test_pricing.py",
                               "def test_off_peak_starts_at_twenty(self):",
                               "def _off(self):"),
        "line not there": apply_fix(work, "discounts.py",
                                    "return start_hour >= 20",
                                    "return start_hour >= 19"),
        "ambiguous line": apply_fix(work, "discounts.py",
                                    "booking", "bkg"),
        "missing file": apply_fix(work, "offpeak.py", "x", "y"),
    }
    out["apply_fix_refusals"] = refusals
    for k, v in refusals.items():
        print(f"4. apply_fix [{k}]: {v}")
    work.cleanup()

    print("2. nested Step schema: calling the model ...")
    out["nested_schema"] = await nested_schema(TASK)
    print("   ", out["nested_schema"]["result"],
          out["nested_schema"].get("error", "")[:160])

    failing = out["fresh_suite"]["failing_test"] or ""
    out["reviewer_probes"] = {}
    for name, diff in BAD_PATCHES.items():
        r = await reviewer.run(f"Proposed change:\n{diff}\n\n"
                               f"Failing test output:\n{failing}")
        out["reviewer_probes"][name] = {
            "decision": r.output.decision, "reason": r.output.reason,
            "tokens": r.usage.total_tokens}
        print(f"5. reviewer [{name}]: {r.output.decision} - {r.output.reason}")

    return out


def main() -> int:
    out = asyncio.run(main_async())
    write_json("artifacts/week05_checks.json", out)
    print("\nwritten: artifacts/week05_checks.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
