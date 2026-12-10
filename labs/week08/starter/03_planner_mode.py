"""Integration finding (week 8, app/agents.py): planner output mode.

    python labs/week08/starter/03_planner_mode.py

The app's planner, three help-desk questions, two output modes:
tool-call output (pydantic-ai default) against PromptedOutput (JSON text).
Writes artifacts/week08_planner_mode.json.
"""
from __future__ import annotations

from datetime import datetime, timezone

from pydantic_ai import Agent, PromptedOutput
from pydantic_ai.exceptions import UnexpectedModelBehavior

from app.agents import PLANNER_PROMPT, Plan, validate_plan
from project.models import LARGE, pydantic_ai_model
from project.trace import write_json

QUESTIONS = [
    "Which form do I use to change the bank details on my waste collection invoice?",
    "How much is the annual fee for a 240 litre bin collected weekly?",
    "When is the recycling centre open on Saturdays?",
]

rows = []
for mode in ("tool", "prompted"):
    agent = Agent(pydantic_ai_model(LARGE),
                  output_type=Plan if mode == "tool" else PromptedOutput(Plan),
                  retries=3, system_prompt=PLANNER_PROMPT)
    for q in QUESTIONS:
        try:
            plan = agent.run_sync(q, model_settings={"temperature": 0.0}).output
            ok, problems = validate_plan(plan)
            rows.append({"mode": mode, "question": q, "valid_output": True,
                         "plan_ok": ok, "problems": problems, "steps": plan.steps})
        except UnexpectedModelBehavior as exc:
            rows.append({"mode": mode, "question": q, "valid_output": False,
                         "plan_ok": False, "error": str(exc)})
        print(rows[-1]["mode"], rows[-1]["valid_output"], rows[-1]["plan_ok"])

write_json("artifacts/week08_planner_mode.json", {
    "date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "model": LARGE.name, "temperature": 0.0, "rows": rows})
