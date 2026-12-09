# Progress

Working file: what is done, what is next, what is unclear. Updated at the end of every work session.
The brief is in [`PROJECT_BRIEF.md`](PROJECT_BRIEF.md), the rubric in [`PROJECT_RUBRIC.md`](PROJECT_RUBRIC.md), the graded report is [`../DECISIONS.md`](../DECISIONS.md).

**Deadline:** Moodle, Fri 11 Dec 2026 23:59 · **Showcase:** Tue 15 Dec 2026
**Setup:** group of 2 (the user + a classmate); the user is currently working on her own · MacBook Air M4 16 GB · Ollama local · models qwen3:4b-instruct, qwen2.5:7b, nomic-embed-text, qwen3-vl:4b
**Repo:** https://github.com/kohhhut/ai-agents-project

---

## Now (next actions, in order)

1. [ ] **Push** the "Week 4 finish" commit to GitHub (push failed: the stored GitHub token is expired; the user pushes from her own terminal with a new token).
2. [x] `artifacts/` un-ignored; week 4 + artifacts + docs committed.
3. [ ] Week 5: user sends the lab materials → put them in `labs/week05/`, do the lab, write the DECISIONS section.
4. [ ] Repeat for weeks 6–13, then week 14 (`check_submission.py --strict`).

## Blockers

- The "Week 4 finish" commit (artifacts, week 4, docs) is local only until pushed.
- **Weeks 5–13 have no section in `DECISIONS.md`.** `check_submission.py` fails without them.

## Open questions

- Who owns which subsystem (user vs classmate)? Needed for the individual reports and the showcase follow-up question. Which parts did the classmate build in weeks 1–4?
- `labs/week03/starter/01_compare.py` defines `BEHAVIOUR` twice (uncommitted edit) — intended?
- Two stale git worktrees under `.claude/worktrees` and `labs/week01/.claude/worktrees` — remove?

---

## Status by week

Legend: ✅ done · 🟡 partial · ⬜ not started

| week | topic | code | artifacts | DECISIONS section | committed |
|---|---|---|---|---|---|
| 1 | stack, first call, variance, cost | ✅ | ✅ `week01_*.json` | ✅ | ✅ |
| 2 | structured-output extractor, zero/few-shot | ✅ | ✅ `week02_*.json` | ✅ | ✅ |
| 3 | router + policy layer, gold set → 34 | ✅ | ✅ `week03_*.json` | ✅ | 🟡 one uncommitted edit |
| 4 | ReAct loop, 2 tools, caps, injection | ✅ | ✅ `week04_*.json` | ✅ (uncommitted) | 🟡 |
| 5 | (Pydantic AI, per week 4 README) | ⬜ | ⬜ | ⬜ | ⬜ |
| 6 | ? | ⬜ | ⬜ | ⬜ | ⬜ |
| 7 | ? | ⬜ | ⬜ | ⬜ | ⬜ |
| 8 | ? | ⬜ | ⬜ | ⬜ | ⬜ |
| 9 | ? (vision, multimodal failure modes — per rubric) | ⬜ | ⬜ | ⬜ | ⬜ |
| 10 | ? | ⬜ | ⬜ | ⬜ | ⬜ |
| 11 | ? (guardrails in code, per DECISIONS wk 4) | ⬜ | ⬜ | ⬜ | ⬜ |
| 12 | ? | ⬜ | ⬜ | ⬜ | ⬜ |
| 13 | ? | ⬜ | ⬜ | ⬜ | ⬜ |
| 14 | showcase + `check_submission.py` | ⬜ | | | |

Fill in the topic column when the lab materials arrive.

## Brief requirements → repository

### Report (`DECISIONS.md`)
- [x] Weeks 1–4 sections
- [ ] Weeks 5–13 sections (decided / rejected / measured, not a diary)
- [x] Run conditions (model, date, temperature) for weeks 1–4
- [ ] AI-assistance declaration section

### Evidence (`artifacts/`, must be committed)
- [x] `traces.jsonl` (165 lines, local only)
- [x] `goldset.json` (44 cases, weeks 2–4, local only)
- [ ] `guard_events.jsonl`
- [ ] `findings.json`
- [ ] every red-team finding has a regression test or a written acceptance

### System capabilities
- [x] calls tools (wk 4: `search_services`, `compute`)
- [ ] plans
- [~] retrieves from a corpus (wk 4 keyword search only)
- [ ] keeps memory
- [ ] reads an image
- [~] evaluation harness (per-week scoring + gold set)
- [ ] guardrails sized, in code (wk 4: prompt-level defences blocked 0/8)
- [~] attacked on purpose (wk 4 notice-board injection)

### Before Moodle
- [ ] Individual report, ~1 page, **one per member, each written by herself** (no assistant: AI-use policy)
- [ ] `python starter/check_submission.py --strict` passes on the last commit
- [ ] repo link to a specific commit submitted
- [ ] `DECISIONS.md` uploaded as a file

### Showcase prep
- [ ] one realistic request end to end, cost + latency on screen
- [ ] one guardrail firing deliberately, with its record
- [ ] one evaluation number with its conditions
- [ ] one thing that does not work + fix + why first
- [ ] answers ready for the four examiner questions
- [ ] the four demo items split between both members; both can explain the whole system and say what they built

## What the rubric rewards (keep in view every week)

Biggest criteria: architecture (4), evaluation (4), guardrails/red team (4).

- **Every pattern choice names the rejected alternative** and what was given up, in cost / latency / reliability / safety — at least one backed by a measured number. (crit. 1)
- **Tools, retrieval, memory and vision compose into one system**, not side by side; memory is actually read back; vision checked against real inputs and the week 9 failure modes; failure paths handled on purpose. (crit. 2)
- **Gold set keeps growing** and contains cases the system once failed; metrics the app cares about; **LLM-as-judge with a judge from a different model family**; runs repeated; every number with input set + model + date; say what the harness can't see. (crit. 3)
- **Layered guardrails sized on measured false-positive cost**, not guessed thresholds; **≥ 3 distinct vulnerability classes** from own red teaming, each with a regression test or written acceptance + reason; `guard_events.jsonl` / `findings.json` readable as a story. (crit. 4)
- **Each week = a decision, not an activity**; euro figures labeled as estimates; say where the system is weak and evidence thin; **specific AI-use declaration**. (crit. 5)
- Showcase: demonstrate (not describe), volunteer the known weakness, admit uncertainty. (crit. 6)

## Carried-over "Deferred" items from DECISIONS

- wk 4: ablate each tool-description clause
- wk 4: read the T-04 trace (agent fails, baseline passes)
- wk 4: scorer can't detect correct answer reached without `compute`
- wk 4: relevance threshold in `handbook.search` so T-10 gets an empty list
- wk 4: repeat runs to separate 3/10 vs 2/10 from noise

---

## Session log

Newest first. One short entry per session: what was done, what was decided.

### 2026-12-09
- Group of 2 (the user + a classmate). Transcribed the rubric into `docs/PROJECT_RUBRIC.md` from screenshots.
- Plan: the user sends one week's lab at a time; we do it here.
- Reviewed the repo state: weeks 1–4 done, week 4 partly uncommitted.
- Added `docs/PROJECT_BRIEF.md` (verbatim brief), this file, and `CLAUDE.md`.
- Removed `artifacts/` from `.gitignore`, committed week 4 + artifacts + docs. Push failed (expired GitHub token).
