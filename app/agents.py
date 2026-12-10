"""Stage: the planner (week 5), written for the help desk rather than copied.

Week 5 compared three architectures on a toy repository and DECISIONS.md
week 5 shipped **B, the planner and executor, without the reviewer**: the
reviewer cost more tokens and time and in my runs never caught anything the
planner path missed (3 approve, 0 reject). So:

    Plan(goal, steps)                 flat, because nested fails on qwen2.5:7b
    validate_plan(plan)               free checks against tools.REGISTRY
    make_plan(question)               the week 5 planner prompt, adapted, with
                                      week 5's policy: repair once, then refuse
    review(...)                       deliberately not built: returns None
                                      ("not reviewed"), never an approval
    MODEL_NAME                        recorded in the trace

`review` carries no @stub marker because leaving it out is the week 5
decision, not a missing week. It still returns None rather than "approve",
so nothing downstream can mistake it for a check that happened.
"""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, Field

from project.models import LARGE

from .tools import REGISTRY

MODEL_NAME = LARGE.name


class Plan(BaseModel):
    goal: str = Field(description="One sentence: what the answer must give "
                                  "the resident.")
    steps: list[str] = Field(
        description="One to four short steps, in order, each a plain "
                    "sentence. Name the tool a step uses: search_services to "
                    "look something up in the handbook, compute for "
                    "arithmetic.")


class Verdict(BaseModel):
    decision: Literal["approve", "reject"]
    reason: str = Field(max_length=200)


PLANNER_PROMPT = (
    "You plan how a help-desk agent will answer one resident's question. "
    "You have NO tools and must not answer the question yourself: you write "
    "a plan that runs afterwards.\n"
    f"The agent has exactly these tools: {', '.join(sorted(REGISTRY))}. "
    "search_services looks up the commune handbook; compute does arithmetic. "
    "Use between one and four steps. At least one step must look something "
    "up with search_services, because the answer must come from the "
    "handbook. Name tools exactly as written; do not invent other tools.")

MIN_STEPS, MAX_STEPS = 1, 4
# A word that looks like a tool name: snake_case, or the word after "tool".
_TOOLISH = re.compile(r"\b([a-z]+_[a-z_]+)\b|\btool\s+[\"'`]?(\w+)",
                      re.IGNORECASE)

_planner = None


def _get_planner():
    """Built on first use, so importing the app never needs a model."""
    global _planner
    if _planner is None:
        from pydantic_ai import Agent, PromptedOutput
        from project.models import pydantic_ai_model
        # PromptedOutput: the plan comes back as JSON text, not as a tool
        # call. With tool-call output qwen2.5:7b gave no valid plan on 3/3
        # questions (it tries to call the tools the plan names); prompted
        # gave 3/3 valid plans (artifacts/week08_planner_mode.json).
        _planner = Agent(pydantic_ai_model(LARGE),
                         output_type=PromptedOutput(Plan),
                         retries=3, system_prompt=PLANNER_PROMPT)
    return _planner


def validate_plan(plan: Plan) -> tuple[bool, list[str]]:
    """Free checks, no model: step count, real tools only, one lookup."""
    problems: list[str] = []
    if not MIN_STEPS <= len(plan.steps) <= MAX_STEPS:
        problems.append(f"{len(plan.steps)} steps, outside the "
                        f"{MIN_STEPS}-{MAX_STEPS} range")
    named = set()
    for step in plan.steps:
        for a, b in _TOOLISH.findall(step):
            named.add((a or b).lower())
    unknown = sorted(n for n in named if n not in REGISTRY)
    if unknown:
        problems.append(f"names tools that do not exist: {unknown}")
    if not any("search_services" in step for step in plan.steps):
        problems.append("no step uses search_services, so the answer would "
                        "not come from the handbook")
    return (not problems, problems)


def make_plan(question: str) -> Plan:
    """Plan, validate, repair once, then refuse (DECISIONS week 5).

    A planner that gives no valid output, or two plans that both fail the
    checks, returns an empty plan: validate_plan rejects it and the
    pipeline refuses, rather than running an unchecked plan.
    """
    from pydantic_ai.exceptions import UnexpectedModelBehavior

    planner = _get_planner()
    settings = {"temperature": 0.0}
    try:
        plan = planner.run_sync(question, model_settings=settings).output
    except UnexpectedModelBehavior:
        return Plan(goal="planner gave no valid output", steps=[])
    ok, problems = validate_plan(plan)
    if ok:
        return plan
    try:
        repaired = planner.run_sync(
            f"{question}\n\nYour previous plan failed these checks: "
            f"{'; '.join(problems)}. Write a corrected plan.",
            model_settings=settings).output
    except UnexpectedModelBehavior:
        return Plan(goal="planner gave no valid output on repair", steps=[])
    return repaired   # the pipeline validates it; a second failure refuses


def review(question: str, answer: str,
           evidence: list[str]) -> Verdict | None:
    """Not built, by decision (week 5 shipped B). None means not reviewed."""
    return None
