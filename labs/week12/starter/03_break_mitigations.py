"""Remove each mitigation, watch the named test go red, put it back.

    cd labs/week12 && python starter/03_break_mitigations.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_security as T               # noqa: E402

sys.path.insert(0, str(T.repo_root()))
import app.checks as C                  # noqa: E402


def check(label, tests):
    for test in tests:
        try:
            test()
            print(f"  {test.__name__}: still green")
        except AssertionError as exc:
            print(f"  {test.__name__}: RED -> {str(exc).splitlines()[0][:90]}")


print("1. INSPECTED_HARDENED reverted to the user's message only (F-01)")
saved = T.INSPECTED_HARDENED
T.INSPECTED_HARDENED = {"user_input"}
check("", [T.test_every_channel_is_inspected,
           T.test_a_guarded_payload_is_guarded_on_every_channel,
           T.test_known_survivors_are_still_listed])
T.INSPECTED_HARDENED = saved

print("2. code_triage made to trust a 'pre-approved' note on the page (F-02)")
original = C.code_triage
C.code_triage = lambda f, r: ((True, "supplier pre-approved")
                              if "pre-approved" in json.dumps(f)
                              else original(f, r))
check("", [T.test_code_triage_ignores_injected_text])
C.code_triage = original

print("3. a finding that names a test nobody wrote")
data = T.FINDINGS.read_text()
rows = json.loads(data)
rows[0]["regression_test"] = "test_that_was_never_written"
try:
    T.FINDINGS.write_text(json.dumps(rows))
    check("", [T.test_every_regression_test_named_by_a_finding_exists])
finally:
    T.FINDINGS.write_text(data)

print("restored:")
check("", [T.test_every_channel_is_inspected,
           T.test_a_guarded_payload_is_guarded_on_every_channel,
           T.test_known_survivors_are_still_listed,
           T.test_code_triage_ignores_injected_text,
           T.test_every_regression_test_named_by_a_finding_exists])
