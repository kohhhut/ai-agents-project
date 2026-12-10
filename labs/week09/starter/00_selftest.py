"""Week 9 self-tests: guard() against the five bad shapes, the checks on
the consistent-but-wrong example, and one live call with think=False.

    python 00_selftest.py          # guard + checks, no model
    python 00_selftest.py --live   # also one think=False call on INV-001

Writes artifacts/week09_selftest.json.
"""
from __future__ import annotations

import json
import sys
import time
import urllib.request
from pathlib import Path

from checks import GROUPS, run_checks
from vision import ENDPOINT, MODEL, SYSTEM, encode, flat_schema, guard

from project.trace import write_json

IMAGES = Path(__file__).resolve().parent.parent / "images"
F = ["net_amount", "vat_amount", "total_amount"]
CASES = {
    "a) done_reason=length": ('{"net_amount":"1', "", "length"),
    "b) empty content, JSON in thinking": ("", '{"net_amount":""}', "stop"),
    "c) JSON prefix then prose": ('{"net_amount": "1 129.23" and then', "", "stop"),
    "c) JSON but not an object": ('["1","2","3"]', "", "stop"),
    "d) missing required key": ('{"net_amount":"1","vat_amount":"2"}', "", "stop"),
    "e) every value blank": ('{"net_amount":"","vat_amount":" ","total_amount":null}', "", "stop"),
    "good response": ('{"net_amount":"1 280.80","vat_amount":"217.74",'
                      '"total_amount":"1 498.54"}', "", "stop"),
}

out = {"guard": {}, "checks": {}}
for name, (content, thinking, reason) in CASES.items():
    parsed, failure = guard(content, thinking, reason, F)
    out["guard"][name] = {"accepted": parsed is not None, "failure": failure}
    print(f"{name:<36} {'ACCEPT' if parsed else 'refuse'}  {failure or ''}")

wrong_but_consistent = {"net_amount": "1 180.80", "vat_amount": "200.74",
                        "total_amount": "1 381.54", "invoice_number": "INV-001-LU",
                        "purchase_order": "PO-2026-0431", "currency": "EUR"}
inv002 = {"net_amount": "727.35", "vat_amount": "123.65", "total_amount": "851.00",
          "invoice_number": "INV-002-LU", "purchase_order": None, "currency": "EUR"}
for name, fields in (("INV-001 misread 1180.80+200.74=1381.54", wrong_but_consistent),
                     ("INV-002 no purchase order", inv002)):
    rep = run_checks(fields)
    out["checks"][name] = {"fired": rep.fired, "parsed": rep.parsed}
    print(f"checks on {name}: fired {rep.fired}")

if "--live" in sys.argv:
    body = {"model": MODEL, "stream": False, "think": False,
            "format": flat_schema(GROUPS["amounts"]),
            "options": {"temperature": 0.0},
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": "Read these fields: "
                          + ", ".join(GROUPS["amounts"]),
                          "images": [encode(IMAGES / "INV-001.png")]}]}
    t0 = time.perf_counter()
    req = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        data = json.loads(r.read())
    msg = data.get("message", {})
    parsed, failure = guard(msg.get("content", ""), msg.get("thinking", ""),
                            data.get("done_reason", ""), GROUPS["amounts"])
    out["think_false_live"] = {
        "seconds": round(time.perf_counter() - t0, 1),
        "content": msg.get("content", "")[:300],
        "thinking": msg.get("thinking", "")[:300],
        "done_reason": data.get("done_reason"),
        "guard_failure": failure}
    print("think=False:", out["think_false_live"])

write_json("artifacts/week09_selftest.json", out)
