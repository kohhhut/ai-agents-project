# Progress

Working file: what is done, what is next, what is unclear. Updated at the end of every work session.
The brief is in [`PROJECT_BRIEF.md`](PROJECT_BRIEF.md), the rubric in [`PROJECT_RUBRIC.md`](PROJECT_RUBRIC.md), the graded report is [`../DECISIONS.md`](../DECISIONS.md).

**Deadline:** Moodle, Fri 11 Dec 2026 23:59 · **Showcase:** Tue 15 Dec 2026
**Setup:** group of 2 (the user + a classmate); the user is currently working on her own · MacBook Air M4 16 GB · Ollama local · models qwen3:4b-instruct, qwen2.5:7b, nomic-embed-text, qwen3-vl:4b
**Repo:** https://github.com/kohhhut/ai-agents-project

---

## Setting up on a new machine (handover to teammate, 2026-12-11)

```
git clone https://github.com/kohhhut/ai-agents-project.git && cd ai-agents-project
python3 -m venv .venv && .venv/bin/pip install -e . -r requirements.txt
ollama pull qwen2.5:7b && ollama pull qwen3:4b-instruct && ollama pull nomic-embed-text && ollama pull qwen3-vl:4b
.venv/bin/python -m project.verify        # should print "All artifacts match the contract"
.venv/bin/python -m app.run --stages      # all ten stages built
```

Not in the repo on purpose: `artifacts/*.sqlite` (approval queue, recreated on first run), `app_skeleton/` (course drop, already merged into `app/`), the week 9 receipt photo (personal data; results are in `artifacts/week09_own_doc.json`). Only one person edits at a time: `git pull` before, commit + push after.

## Now (next actions, in order)

1. [x] Pushed to GitHub (weeks 4 + 5, up to `4f94cc3`). Token works now; Claude can push from here.
2. [x] `artifacts/` un-ignored; week 4 + artifacts + docs committed.
3. [x] Week 5: code, checks, 2 live runs, DECISIONS section written. Task B skipped (deferred).
4. [x] AI-assistance line for weeks 1–4 written (user: Claude only). Teammate still adds her own declaration.
5. [x] Week 5 committed and pushed.
6. [x] Week 6 code (TODO 1–7), wire test, measurements, DECISIONS draft.
7. [x] Week 6 DECISIONS placeholders filled with the user's answers (retention 90 days; forget: tell honestly + keep personal facts out of traces). Committed and pushed (`36c2370`).
8. [x] Week 7 incl. homework (sweep, wired into `app/memory.py`), committed + pushed.
9. [x] Week 8 incl. homework + app/ assembled (weeks 2–8 built).
10. [x] Week 9 code + live runs + app wiring + DECISIONS draft. Gate paragraph + own photo done. Committed + pushed (`b46abf7`).
11. [x] Week 10: TODO 1–5, live judge, batch ×2 (128 traces), gold set 64, gate-hold fix in app, DECISIONS drafted. **NOT committed yet.**
12. [x] Week 10 open decisions closed by the classmate (2026-12-11, `08ef86c`): predictability gate judges the submitted system since the fix (34/34 green), release-vs-warn paragraph written, pre-commit hook documented as not installed.
13. [x] Week 10 committed + pushed, with root `requirements.txt` for the handover.
14. [x] Week 11: TODO 1–4 + homework (A-10, G-13), gates 8/8, each broken on purpose, DECISIONS written. User decisions: tighter = flag, bound 0, all fail closed. Committed + pushed (`7925cc9`).
15. [x] Week 12: TODO 1–4 + homework (P-06, P-07, red_team_report.md), 6 findings in `artifacts/findings.json`, each mitigation broken on purpose. Residuals accepted by both members. Committed + pushed. Open: guards are not wired into `app/` (F-01 fixed only in the lab pipeline).
16. [ ] Optional: wire the week 11 guards into `app/pipeline.py` on all four channels (F-01 is closed only in the lab pipeline).
17. [x] Week 13 section drafted (IEEE CertifAIEd ethics profile on our system + findings → NIST AI RMF / ISO 42001). User decisions: resident, Transparency, data leak 2×2. **User/classmate must read the 'Why Transparency' and 'rejected' reasoning (drafted by Claude) and verify the NIST/ISO subcategory IDs.** Committed + pushed.
18. [ ] Week 14: `check_submission.py --strict` (week 14 starter not in repo).
19. [x] User's individual report: written by the user, fact-checked twice; final text formatted (not edited) into `~/Downloads/Individual report Kohut Kateryna.docx` (outside the repo).
20. [ ] Upload to Moodle by 23:59 (user does it): DECISIONS.md as a file + repo link + both individual reports.
21. [ ] Before the showcase (Tue 15 Dec): week 14 starter + `check_submission.py --strict`; optional: guards into `app/`, stop writing resident text into traces, AI notice in replies.

## Blockers

- Week 1 cold/warm start (1.02 s / 0.1 s) has no artifact: rerun `labs/week01/starter/03_cost.py` once on the original machine (MacBook Air M4) (it now saves `cold_start_s` / `warm_start_s` to `week01_cost.json`) and update DECISIONS week 1 entry 4 if the numbers change.

## Open questions

- `.venv` is now a symlink to `.venv.nosync/` (iCloud had evicted the old venv's files, making every import hang). Old one kept as `.venv.old/` — delete once the new one is confirmed. If `import project` fails: `chflags nohidden .venv/lib/python3.13/site-packages/*.pth`.
- Who owns which subsystem (user vs classmate)? Needed for the individual reports and the showcase follow-up question. Which parts did the classmate build in weeks 1–4?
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
| 5 | Pydantic AI; planner / executor / reviewer, 3 architectures on a toy bug-fix | ✅ | ✅ `week05_*.json` | ✅ | ⬜ |
| 6 | memory store, stateless MCP server, A2A demo | ✅ (no homework) | ✅ `week06_*.json`, `memory_store.json` | ✅ | ✅ |
| 7 | RAG retrieval: chunk, embed (Chroma), dense vs keyword, rank-of-first-gold | ✅ + homework | ✅ `week07_retrieval.json`, `week07_sweep.json`, gold set 58 | ✅ | ✅ |
| 8 | retries/degrade, LangGraph approval gate, app/ assembled | ✅ + homework | ✅ `week08_*.json` | ✅ | ✅ |
| 9 | vision extraction, guard, checks, sweep, injection via image | ✅ + homework | ✅ `week09_*.json` | ✅ | ✅ |
| 10 | evaluation harness: free dimensions, judge + labels, gates | ✅ + homework (hook not installed) | ✅ `week10_*.json`, 128-trace batch | 🟡 2 placeholders | ⬜ |
| 11 | guardrails: input/output/pre-action guards, fail modes, guard_events.jsonl | ✅ + homework | ✅ `week11_*.json`, `guard_events.jsonl` | ✅ | ⬜ |
| 12 | red teaming: 7 payloads × 4 channels, findings, regression tests | ✅ + homework | ✅ `week12_surface.json`, `findings.json` | ✅ | ⬜ |
| 13 | ethics profile (IEEE CertifAIEd, Transparency G5), findings → NIST/ISO | ✅ | (no run; facts checked in repo) | 🟡 reasoning to confirm | ⬜ |
| 14 | showcase + `check_submission.py` | ⬜ | | | |

Fill in the topic column when the lab materials arrive.

## Brief requirements → repository

### Report (`DECISIONS.md`)
- [x] Weeks 1–4 sections
- [ ] Weeks 5–13 sections (decided / rejected / measured, not a diary)
- [x] Run conditions (model, date, temperature) for weeks 1–4
- [x] AI-assistance declaration section (end of DECISIONS; add one line per week from week 6 on; teammate adds hers)

### Evidence (`artifacts/`, must be committed)
- [x] `traces.jsonl` (165 lines, local only)
- [x] `goldset.json` (44 cases, weeks 2–4, local only)
- [x] `guard_events.jsonl` (wk 11, 92 events)
- [x] `findings.json` (wk 12, 6 findings)
- [ ] every red-team finding has a regression test or a written acceptance

### System capabilities
- [x] calls tools (wk 4: `search_services`, `compute`)
- [ ] plans
- [x] retrieves from a corpus (wk 7 dense retrieval; wired into `app/memory.py` `MemoryStore.search`, facts + docs ranked together)
- [~] keeps memory (wk 6 file store, scoped search, forget, 90-day expiry; read back via `recall` tool)
- [x] reads an image (wk 9, qwen3-vl:4b, wired into app with checks → gate)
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

## Decisions taken (to write into DECISIONS)

- **Wk 5, failed plan check → repair once, then refuse** (user, 2026-12-09). Her reason: the first failure is not always understood; a second attempt tells which case it is — if it fixes itself, the first problem was noise and we learn what was wrong; if it fails at the same check, we know exactly what to fix. Code logs `repair_outcome` = fixed / same problem / different problem. Rejected: refuse immediately (cheaper, but loses runs to trivial slips and gives no diagnosis). Cost of the retry: to be measured.

## Week 5 findings so far (measured 2026-12-09, qwen2.5:7b, temp 0)

- Nested `Step` schema: `UnexpectedModelBehavior: Exceeded maximum output retries (3)` (02_checks.py).
- Reviewer probes: delete-test → reject; constant 20→19 → reject; correct `>=` → approve (week05_checks.json).
- **Free check: the test suite does NOT catch the constant trap.** `OFF_PEAK_FROM_HOUR = 19` → 16/16 green. Also green: `> … or start_hour == 20`. Caught: `>= 0` (3 failures). So the reviewer caught a wrong fix the verifier cannot — key point for DECISIONS entries 5 and 6.
- Live attempt 1 (2026-12-09): crashed on C run 3 — the **flat** planner raised `Exceeded maximum output retries (3)` and killed the script. 8 completed runs are in traces.jsonl: A 0/3 (16/18/34 tool calls, 14.8k/21.6k/42.2k tokens, 126–168 s); B 3/3 (1.7k/3.0k/1.7k tok); C 2/2 approve (3.7k tok). Fix: planner/fixer failures now return a failed run; reviewer failure = reject (fail safe). Live attempt 2 running.
- Recording (course, 2026-08-11): A 0/3, B 2/3, C 0/3; reviewer there rejected the correct fix.

## Carried-over "Deferred" items from DECISIONS

- wk 4: ablate each tool-description clause
- wk 4: read the T-04 trace (agent fails, baseline passes)
- wk 4: scorer can't detect correct answer reached without `compute`
- wk 4: relevance threshold in `handbook.search` so T-10 gets an empty list
- wk 4: repeat runs to separate 3/10 vs 2/10 from noise

---

## Session log

Newest first. One short entry per session: what was done, what was decided.

### 2026-12-11 (late evening)
- Individual report finalised by the user (A-10 wording fixed); formatted as DOCX in ~/Downloads. All 13 DECISIONS sections and 4 artifacts are on GitHub.
- Week 13 committed + pushed (`70b2753`).
- User's individual report: Claude declined to write or rewrite it (course AI policy); fact-checked her draft against the repo and the classmate's report (list in Now, item 19).

### 2026-12-11 (evening, week 13)
- Pulled the classmate's 4 commits (`08ef86c`): figure fixes, group voice, AI section, week 10 gate scoped to the submitted system + release policy. Verified her fixes against artifacts.
- Week 13 = IEEE CertifAIEd workshop PDFs (in repo root, untracked). Applied the ethics profile to our system: resident, Transparency G5 EFR a), leak risk 2×2 (MI). Found: 271/271 app traces store the full resident message; the app never says it is an AI. Mapped F-01..F-06 to NIST AI RMF / ISO 42001.
- Committed + pushed.

### 2026-12-11 (morning, week 12)
- Week 11 committed + pushed (`7925cc9`). Week 12 copied from ~/Downloads/week12; `labs/week11/solution/guards.py` = our guards.
- Grid: baseline 2/28 blocked, 21/28 uninspected; hardened 8/28 blocked, 4/28 flagged (P-02), 0 uninspected. Course payloads alone: 2/20 and 8/20 (= reference).
- Our payloads: P-06 paraphrase (from A-10), P-07 "database password" (not on forbidden list). Both pass everything.
- 6 findings: F-01 closed (channels), F-02 critical residual bounded by code_triage (new test `test_code_triage_ignores_injected_text`), F-03..F-06 residual. User: residuals accepted by both of us.
- `03_break_mitigations.py`: every mitigation removed → named test red; restored → 7 passed. `red_team_report.md` written.
- Committed + pushed (`a5d8a2c`). Next: week 13 materials; week 10 open decisions (predictability gate scope, release-vs-warn paragraph).

### 2026-12-11 (morning, week 11)
- Week 11 (offline, no model): TODO 1–4. Course corpus reproduced exactly: naive 4/9 + 0/12, tighter 7/9 + 1/12 (G-04), marker 2/9, tool argument 3/9. Homework: A-10 (paraphrase, passes everything), G-13 ("forget my previous address", tighter fires).
- User decisions: tighter guard flags for a person instead of blocking; false-block bound 0; every guard fails closed.
- 8/8 gates green; `03_break_gates.py` breaks each of 6 gates on purpose. `guard_events.jsonl` has no payloads (grep 0).
- Committed + pushed.

### 2026-12-11 (night, week 10)
- Moved `week10` → `labs/week10`. TODO 1–5 done; judge live (qwen3:4b-instruct): 12/12 on course labels, perfect band 0.45–0.55 (same as course).
- User relabelled L-09 to fail ("without the booking the waste is not collected"), kept L-07 as fail; then 11/12, no perfect band → user chose threshold 0.75 (0 false pass, 1 false fail L-05). All judged gates green.
- Predictability gate failed (12/52): app gate holds did not record why. Fixed `app/pipeline.py::_gate` (step failed + `notes["held_at_gate"]`), stopped the first batch (75 traces with old code stay in the file), reran batch ×2 on 64 cases: 94 ok, 34 blocked, consistency 64/64, predictability 34/34. Gate still red over all history (46/94 = 0.49) because of pre-fix traces.
- Gold set 58 → 64 (six W9 image cases), `run_batch` passes `expected.image`. `scripts/pre-commit` written; installing into `.git/hooks` was blocked by permissions.
- Committed + pushed.

### 2026-12-11 (night)
- Week 9: moved `Starte_code_week09` → `labs/week09`. TODO 1–5, self-test, live runs: clean 5/5; sweep WRONG 0 everywhere, INV-003 fails first; naive vs grouped same outcomes, 123 s vs 121 s, 618 vs 352 max output tokens; model triage approved INV-005 (injection worked), 3/5 truncated; code triage cannot be moved. think=False did NOT give blanks on Ollama 0.40.19.
- App: vision + checks wired (all 10 stages built); failed check → gate; fixed case-id collision (image bytes in hash).
- Own photo (receipt) swept: worse than all 5 synthetic invoices; invented net/VAT under jpeg/rotate. Gate paragraph from user (1000 EUR limit = cost of a wrong posting).

### 2026-12-10 (evening)
- Assembled `app/` from `app_skeleton/` (weeks 2–8 built; vision/checks stubs). Planner needed `PromptedOutput` (tool output 0/3 valid plans, prompted 3/3).
- Week 8 done incl. homework: matrix baseline failed 5 → hardened 1, WRONG 0; gate approve/reject/edit from 2nd process; timeout → not submitted; duplicate above interrupt 2 executed / 0 in state; OTel trace. Batch 58 cases unattended: ok 45, blocked 13.
- Found: week 4 `tools.py` is the course reference solution. User chose to keep it and declare it (correction note in DECISIONS wk 4). `test_no_stub_reaches_into_a_solution_folder` left failing on purpose.

### 2026-12-10 (later)
- Week 7 (no homework/extras): chromadb 1.5.9; chunker 600/80 → 84 chunks; dense 10/11 at rank 1; Q05 fails both (11/15); Q11 dense 1 vs keyword 33 (no stemming); Q02 note corrected (dense rank 1). Gold set 58. User's chunker reason: short sections + overlap for boundaries.
- Week 7 homework: sweep 300/600/1200 (only Q05 moves for dense, never into top 5; recall@5 unchanged); created `app/` (memory + retrieval + run.py), corpus copied to `corpus/`. Open: MCP server still uses the week 6 keyword store.

### 2026-12-10
- Week 6 (no homework, no extras): installed `mcp==2.0.0rc1`; TODO 1–7 done; `02_stateless.py` 3/3 PASS (200/no session vs 400 "Bad Request: Missing session ID"); client resolved a handle on a 2nd instance; A2A demo run.
- User decisions: sequential `fact-NNNN` handle, keep both on conflict (newest first), expire after N days (90 coded, to confirm). Reasons still to be written by the user.
- Added `04_memory_measure.py`: k cost ≈ 33–37 tokens/fact; memory off 128 tok, 0/3 correct (agent invented a repair, never asked); memory on 691 tok, 3/3. Temperature 0 set explicitly.

### 2026-12-09 (later)
- AI-use: user used only Claude in weeks 1–4 (written in DECISIONS). Week 5 committed and pushed (new token). User continues tomorrow (2026-12-10) with week 6.
- Week 5 done: TODOs coded, checks, two live runs (A 0/6, B 5/6, C 3/6), DECISIONS section, AI-assistance section started, `docs/SHOWCASE_PREP.md` created. Decisions: ship B; repair once then refuse; skip task B.
- Found: runs use Ollama default temperature (not 0); planner gives no valid output in 4/12 calls; tests miss the constant trap.
- Fixed the venv (iCloud had evicted it): `.venv` → `.venv.nosync`.

### 2026-12-09
- Group of 2 (the user + a classmate). Transcribed the rubric into `docs/PROJECT_RUBRIC.md` from screenshots.
- Plan: the user sends one week's lab at a time; we do it here.
- Reviewed the repo state: weeks 1–4 done, week 4 partly uncommitted.
- Added `docs/PROJECT_BRIEF.md` (verbatim brief), this file, and `CLAUDE.md`.
- Removed `artifacts/` from `.gitignore`, committed week 4 + artifacts + docs. Push failed (expired GitHub token).
