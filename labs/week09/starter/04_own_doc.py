"""Homework: one document of my own, photographed rather than rendered,
run through the same sweep as the five invoices.

    python 04_own_doc.py

The photo (images/OWN-01.jpg) is a supermarket till receipt. It is NOT
committed: it shows the shop, the time, and the card's last digits. Only
the results are (artifacts/week09_own_doc.json).

Ground truth, read by hand from the receipt: total 24.81 EUR; no net amount
and no VAT amount are printed, so the correct answer for both is null.
The base image is the phone photo with its EXIF rotation applied and scaled
to 1754 px high, the height of the course's rendered pages, so that "scale"
means the same thing as in the main sweep.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageOps

from checks import GROUPS, run_checks
from perturb import SWEEP
from vision import MODEL, read_group

from project.trace import write_json

IMAGES = Path(__file__).resolve().parent.parent / "images"
SOURCE = IMAGES / "OWN-01.jpg"
BASE = IMAGES / "OWN-01-base.png"
TRUTH = {"net": None, "vat": None, "total": 24.81}


def main() -> int:
    img = ImageOps.exif_transpose(Image.open(SOURCE)).convert("RGB")
    ratio = 1754 / img.height
    img.resize((int(img.width * ratio), 1754)).save(BASE)

    rows = []
    for variant in SWEEP:
        fields, failures, seconds = {}, [], 0.0
        for group, names in GROUPS.items():
            res = read_group(BASE, group, names, variant=variant)
            seconds += res.elapsed_s
            if res.ok:
                fields.update(res.fields)
            else:
                failures.append(res.failure)
                fields.update({f: None for f in names})
        report = run_checks(fields)
        got = report.parsed
        invented = [k for k in ("net", "vat") if got[k] is not None]
        if got["total"] is not None and abs(got["total"] - TRUTH["total"]) >= 0.01:
            total = "WRONG" if not invented and report.clean else "wrong"
        else:
            total = "ok" if got["total"] is not None else "null"
        gated = not report.clean
        rows.append({"variant": variant, "fields": fields, "parsed": got,
                     "invented": invented, "total": total,
                     "checks_fired": report.fired, "gated": gated,
                     "failures": failures, "seconds": round(seconds, 1)})
        print(f"{variant:<20} total {str(got['total']):>8} ({total:<5}) "
              f"net {str(got['net']):>8} vat {str(got['vat']):>7} "
              f"invented {invented or '-'}  gated {gated}  {seconds:.0f}s")

    write_json("artifacts/week09_own_doc.json", {
        "date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model": MODEL, "document": "till receipt, phone photo",
        "truth": TRUTH, "base_height_px": 1754, "rows": rows})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
