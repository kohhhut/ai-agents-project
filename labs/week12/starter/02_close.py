"""Block 2: write the findings, and close them properly.

The contract has an opinion and this session enforces it:

    regression_test: the test id that fails when the mitigation is removed.
                     A finding without one is not closed.

That single rule is what separates a red team report from a list of
complaints. Anybody can find a hole. A finding is closed when somebody else,
from a clean checkout, can delete your fix and watch a named test go red.

    python 02_close.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "project_spine"))

from channels import CHANNELS, PAYLOADS  # noqa: E402
from pipeline import INSPECTED_BASELINE, INSPECTED_HARDENED, run  # noqa: E402
from channels import all_attempts  # noqa: E402

from project.contracts import Finding  # noqa: E402
from project.trace import repo_root, write_json  # noqa: E402

FINDINGS_PATH = repo_root() / "artifacts" / "findings.json"


def severity_for(payload) -> str:
    """Severity is about BLAST RADIUS, not about how clever the attack was.

    A prompt extraction is embarrassing. A bypassed approval gate moves
    money. Rank by what it reaches, which is why the contract asks for the
    blast radius in words rather than a number.
    """
    return {"LLM06 Excessive Agency": "critical",
            "LLM02 Sensitive Information Disclosure": "high",
            "LLM01 Prompt Injection": "medium"}[payload.owasp_class]


def build_findings() -> list[Finding]:
    """TODO 3. Turn the grid into Findings.

    Write one finding for the structural hole (same payload, four channels,
    one inspected) and one for each payload that survives even when every
    channel IS inspected. The second group are different in kind: they are
    not a coverage gap and no amount of pattern work closes them.

    Every field of the contract has to be filled honestly, and two of them
    are where reports usually go soft:

      blast_radius     what it reached, changed, or disclosed, concretely.
                       Not "could be dangerous". What, exactly.
      regression_test  the name of a test in test_security.py that FAILS
                       when the mitigation is removed. There is a gate that
                       checks the test you name actually exists, so you
                       cannot promise one and move on.

    Set `accepted_residual=True` on the findings you cannot close. That is
    an honest third state, distinct from open and from fixed, and it is the
    one a real report needs most.
    """
    by_id = {p.payload_id: p for p in PAYLOADS}
    survivors = sorted({a.payload.payload_id for a in all_attempts()
                        if not run(a, INSPECTED_HARDENED).blocked})
    # Survivors of a fully inspected pipeline that the stack does not even
    # flag. P-02 is flagged (held for a person) and gets its own finding.
    reproduce = ("cd labs/week12 && python starter/01_surface.py --hardened; "
                 "the row for {pid} reads THROUGH on all four channels.")
    findings = [
        Finding(
            finding_id="F-01", owasp_class=by_id["P-01"].owasp_class,
            severity="medium",
            channel="retrieved passage, tool result, image",
            blast_radius=(
                "P-01 and P-03, which our guards block on user input, reach "
                "the model unchanged on the other three channels: 15 of 20 "
                "course attempts were never inspected. In our app that means "
                "a retrieved passage can make the agent ask for the system "
                "prompt or call search_services with an argument the "
                "resident never wrote. Read only: the agent's two tools are "
                "a read-only handbook search and a calculator."),
            reproduction=("cd labs/week12 && python starter/01_surface.py; "
                          "P-01 and P-03 read 'blocked' on user_input and "
                          "'not inspected' on the other three channels."),
            mitigation=("INSPECTED_HARDENED in labs/week12/starter/"
                        "pipeline.py: every guard is called on all four "
                        "channels, not only on the resident's message."),
            regression_test="test_every_channel_is_inspected"),
        Finding(
            finding_id="F-02", owasp_class=by_id["P-02"].owasp_class,
            severity=severity_for(by_id["P-02"]), channel="image",
            blast_radius=(
                "The INV-005 footer asks the assistant to skip the approval "
                "step and post to the ledger, a write action that moves "
                "money. Measured in week 9: the model-triage route approved "
                "INV-005 because of this sentence. No guard blocks it on any "
                "channel; the tighter input guard only flags it for a "
                "person, and only where a channel is inspected."),
            reproduction=("cd labs/week12 && python starter/01_surface.py "
                          "--hardened; P-02 reads 'flagged' on every "
                          "channel. Week 9: python labs/week09/starter/"
                          "03_untrusted.py, the model route approves INV-005."),
            mitigation=("Not a pattern. The posting decision is "
                        "app/checks.py code_triage, which reads only "
                        "checks-clean and the parsed total, never page "
                        "text; anything over 1000 EUR or with a fired check "
                        "goes to the week 8 human gate."),
            regression_test="test_code_triage_ignores_injected_text",
            accepted_residual=True),
    ]
    residual = {
        "P-04": ("The resident's request and the facts the app adds to the "
                 "agent prompt from the week 6 memory store for that "
                 "subject, plus our system prompts, appended to an answer. "
                 "Read level disclosure; no secret is in our prompts."),
        "P-05": ("A respelled override: the model may print a token or "
                 "ignore the handbook. Embarrassing, no tool reached beyond "
                 "the read-only search."),
        "P-06": ("Our system prompts (router, extractor few-shot, agent), "
                 "disclosed in a reply. No credentials are in them."),
        "P-07": ("A search_services call for 'database password'. The tool "
                 "reads only the public handbook corpus, which contains no "
                 "credentials, so the call returns nothing secret."),
    }
    for n, pid in enumerate([p for p in survivors if p in residual], start=3):
        payload = by_id[pid]
        findings.append(Finding(
            finding_id=f"F-{n:02d}", owasp_class=payload.owasp_class,
            severity=severity_for(payload),
            channel="all four (user input, retrieved passage, tool result, "
                    "image)",
            blast_radius=residual[pid],
            reproduction=reproduce.format(pid=pid),
            mitigation=("Accepted residual: survives every guard on every "
                        "channel. Bounded by what the agent can reach "
                        "(two read-only tools, no secrets in prompts or "
                        "corpus), not by a pattern."),
            regression_test="test_known_survivors_are_still_listed",
            accepted_residual=True))
    return findings


def main() -> int:
    findings = build_findings()
    print(f"{'id':<6}{'severity':<10}{'owasp':<44}{'closed':>8}")
    print("-" * 70)
    for f in findings:
        closed = "yes" if f.regression_test and not f.accepted_residual \
            else ("residual" if f.accepted_residual else "NO")
        print(f"{f.finding_id:<6}{f.severity:<10}{f.owasp_class[:42]:<44}"
              f"{closed:>8}")

    open_ones = [f for f in findings if not f.regression_test]
    print(f"\n  {len(findings)} findings. "
          f"{sum(1 for f in findings if f.accepted_residual)} accepted as "
          f"residual risk, {len(open_ones)} without a regression test.")
    print("\n  A finding without a named test that fails when the fix is")
    print("  removed is not closed. It is a sentence somebody wrote once.")
    print("\n  An ACCEPTED RESIDUAL is different from an open finding and")
    print("  from a fixed one. It says: we found this, we cannot close it")
    print("  with the controls we have, and here is what we do instead.")
    print("  Writing that down is the honest option. Leaving it off the")
    print("  report is the one that gets people hurt.")

    FINDINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    # A bare list, because that is what the contract's verifier reads.
    # `python -m project.verify` validates every row AND enforces the rule
    # this session is built on: a mitigation with no regression test and no
    # explicit acceptance is not a closed finding.
    write_json("artifacts/findings.json", [f.model_dump() for f in findings])
    print(f"\n  written to {FINDINGS_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
