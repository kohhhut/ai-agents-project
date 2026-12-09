# Project rubric

> Transcribed from the course's `project_rubric.md` (Moodle screenshots, 2026-12-09). Do not edit the rubric text.

BPINFOR-132, Designing, Verifying, and Shipping AI Agents. Worth 40 percent of the course, marked out of 20 points.

The project is marked on design and verification reasoning. The mechanical floor, that the evidence files exist and validate, is checked by `check_submission.py` and carries no marks of its own. Everything below is about the quality of what those files contain and how well you can defend it.

Six criteria, weighted. Read this in week 3, not in December.

| # | Criterion | Points | Outcomes |
|---|---|---|---|
| 1 | Architecture and pattern justification | 4 | 6, 12 |
| 2 | Implementation and integration | 3 | 7, 10 |
| 3 | Evaluation harness and evidence | 4 | 8 |
| 4 | Guardrails and red-team work | 4 | 9, 11 |
| 5 | The report and the honesty of the evidence | 3 | 12 |
| 6 | The showcase defense | 2 | 12, 14 |
| | **Total** | **20** | |

Within each criterion, four levels. The point value shown is the top of that level's band, and an examiner may mark between levels.

---

## 1. Architecture and pattern justification, 4 points

Outcomes 6 and 12. Whether the system's shape is a decision rather than an accident.

| Level | Points | What it looks like |
|---|---|---|
| Excellent | 4 | Every significant pattern choice names the alternative that was rejected and what was given up by rejecting it. The trade-off is stated in cost, latency, reliability, or safety, and at least one of those is backed by a number the team measured. The composition is coherent: patterns are not stacked because the course taught them. |
| Good | 3 | Choices are justified and the reasoning is sound, but alternatives are named without being costed, or the justification leans on what the course did rather than on what this application needs. |
| Adequate | 2 | The architecture is described accurately and works, but the reasoning is post-hoc. Patterns are present because the labs introduced them, and no rejected alternative appears anywhere. |
| Insufficient | 0 to 1 | The architecture is undocumented, incoherent, or justified only by novelty or vendor preference. |

## 2. Implementation and integration, 3 points

Outcomes 7 and 10. Whether the pieces are actually joined up.

| Level | Points | What it looks like |
|---|---|---|
| Excellent | 3 | Tool use, retrieval, and memory are integrated into one working system, and the vision step is integrated rather than bolted on, with its multimodal failure modes checked against real inputs. Failure paths are handled deliberately, not by a bare try block. |
| Good | 2.5 | All the required capabilities are present and working, with integration that is sound but thin in places, or a vision step that runs without being validated against the failure modes from week 9. |
| Adequate | 1.5 | The capabilities exist but sit side by side rather than composing. One of them is present in name only, for example a memory store nothing reads back. |
| Insufficient | 0 to 1 | Required capabilities are missing, or the system does not run on the submitted commit. |

## 3. Evaluation harness and evidence, 4 points

Outcome 8. This is the criterion that most reliably separates projects.

| Level | Points | What it looks like |
|---|---|---|
| Excellent | 4 | A gold set that grew across the semester and contains cases the system once failed. Automated metrics that measure something the application actually cares about. An LLM-as-judge protocol with a named bias control, such as a judge from a different model family. Every number is reported with its conditions: which input set, which model, which date. The team knows what the harness cannot see. |
| Good | 3 | A real harness with a gold set and metrics, run more than once, numbers mostly reported with their conditions. Judge bias is acknowledged but not controlled, or the gold set stopped growing partway through. |
| Adequate | 2 | A harness exists and produces a number, but it was built late, run once, and measures whatever was easiest to measure. Conditions are missing from most figures. |
| Insufficient | 0 to 1 | No harness, or a harness that reports a number nobody can reproduce or explain. |

## 4. Guardrails and red-team work, 4 points

Outcomes 9 and 11. Whether the team went looking for its own failures.

| Level | Points | What it looks like |
|---|---|---|
| Excellent | 4 | Layered guardrails that fail safe, sized against measured false-positive cost rather than set at a guessed threshold. At least three distinct classes of vulnerability found by the team's own red teaming, each closed by a regression test or accepted in writing with a stated reason. `guard_events.jsonl` and `findings.json` tell a story an examiner can follow. |
| Good | 3 | Guardrails work and three vulnerability classes are documented with mitigations, but thresholds are asserted rather than measured, or some findings are closed informally. |
| Adequate | 2 | Guardrails are present and one or two vulnerability classes are found, mostly by repeating the lab exercise rather than by probing this application. Residual risk is not stated. |
| Insufficient | 0 to 1 | Guardrails are absent or purely cosmetic, or findings are left open with neither a test nor an acceptance. |

## 5. The report and the honesty of the evidence, 3 points

Outcome 12. `DECISIONS.md` plus the artifacts it points at. The related outcome 13, appraising public claims about GenAI products, is examined in the written exam rather than here.

| Level | Points | What it looks like |
|---|---|---|
| Excellent | 3 | Every week from 1 to 13 has a section that records a decision, not an activity. Numbers carry their conditions. Estimates are labeled as estimates, including the euro figures, which are estimates on this stack because nothing is billed. The report says plainly where the system is weak and where the evidence is thin. The AI-use declaration is present and specific. |
| Good | 2.5 | Complete and readable, with most decisions recorded and most numbers conditioned. Some sections describe work rather than choices. The declaration is present but vague. |
| Adequate | 1.5 | Sections exist for most weeks but read as a diary. Numbers appear without conditions. The report reads like the reference skeleton, which contains no reasoning by design. |
| Insufficient | 0 to 1 | Weeks missing, or the report contradicts the artifacts. |

An estimate presented as a measurement is falsified data and is handled under the academic integrity rules, not by a low mark on this criterion.

## 6. The showcase defense, 2 points

Outcomes 12 and 14. Live, in the week 14 practical.

| Level | Points | What it looks like |
|---|---|---|
| Excellent | 2 | All four required items shown inside the slot. Answers to the examiner's questions are specific and admit uncertainty where it exists. The known weakness is volunteered rather than extracted. Every member answers, and each can say what they built and what they decided inside it. |
| Good | 1.5 | The four items are shown and the questions are answered competently, with some answers general where they should be specific. |
| Adequate | 1 | Items are described rather than demonstrated. Answers stay at the level of what the course taught rather than at the level of this system. |
| Insufficient | 0 to 0.5 | The demonstration does not happen, or the team cannot answer questions about its own system. |

A group cut off by the clock keeper keeps its mark in full. The mark comes from the report, the repository, and the answers, not from finishing a script, so running out of time costs nothing on this criterion.
