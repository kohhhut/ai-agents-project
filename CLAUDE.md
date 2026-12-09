# ai-agents-project

Course project for BPINFOR-132 "Designing, Verifying, and Shipping AI Agents": one agentic application built lab by lab (weeks 1–13), shown at the week 14 showcase.

## Start of every session

1. Read `docs/PROGRESS.md`: the "Now" list, blockers and open questions.
2. Glance at `git status` and the last few commits to see what changed since the log.
3. Tell the user in two or three lines where things stand and what is next, then ask what to work on (or continue with "Now" item 1).

## End of every session (or when the user says "сохрани прогресс" / "save progress")

Update `docs/PROGRESS.md`:
- tick off what got done (status table, checklists, "Now" list);
- rewrite "Now" so the first item is the real next step;
- add new questions, drop answered ones (move the answer into the relevant place);
- add a short dated entry at the top of the "Session log": what was done and what was decided.

Do not commit or push unless the user asks.

## Files

- `docs/PROJECT_BRIEF.md`: the course brief, verbatim. Never edit the brief text.
- `docs/PROGRESS.md`: working status, to-do, questions, session log. Not graded.
- `DECISIONS.md`: **the graded report**. One section per week, 1–13: what was decided, what was rejected, what was measured, under which conditions (model, date, temperature).
- `project/`: shared spine (contracts, trace, prices, verify, fixtures); tests in `tests/`.
- `labs/weekNN/`: lab materials; the student's work is in `labs/weekNN/starter/`. Each week has `README.md` and `checklist.md`.
- `artifacts/`: evidence the labs produce (`traces.jsonl`, `goldset.json`, per-week result JSON). Required in the final repo: `traces.jsonl`, `goldset.json`, `guard_events.jsonl`, `findings.json`.

Run things with the project venv: `.venv/bin/python labs/weekNN/starter/<script>.py`. Models are served locally by Ollama.

## Rules that matter for the grade

- **Never invent a measured number.** Every figure in `DECISIONS.md` must come from a run that actually happened, with its artifact or trace. If a number is not measured yet, leave a placeholder and say so. Presenting generated output as a measured result counts as falsified data under the course rules.
- `DECISIONS.md` is written in the student's voice. Draft and suggest, but the reasoning ("why this, what was rejected") must be the student's own; ask rather than make up a justification.
- Group project of two (the user and a classmate). Each member's individual report must be written by that member, not by an assistant: do not draft them. Both members must be able to explain the whole system at the showcase, so keep explanations clear enough to pass on.
- Keep a record of AI assistance used, for the declaration section the report needs.
- Talk to the user in Russian; the repository content (code, DECISIONS, docs) stays in English.
