"""Week 7 homework: the chunk sweep at 300, 600 and 1200 characters.

    python 02_sweep.py

Same corpus, same gold set, same overlap (80), three chunk sizes. Reported
per question by name, not as a mean: the mean barely moves. The gold set
names sections, so it scores every size without being rewritten.
Writes artifacts/week07_sweep.json.
"""

from __future__ import annotations

import importlib.util
import time
from pathlib import Path

from project.trace import write_json

SIZES = (300, 600, 1200)
OVERLAP = 80

spec = importlib.util.spec_from_file_location(
    "retrieve", Path(__file__).with_name("01_retrieve.py"))
retrieve = importlib.util.module_from_spec(spec)
spec.loader.exec_module(retrieve)


def main() -> int:
    runs = {}
    for size in SIZES:
        t0 = time.perf_counter()
        rows = retrieve.run_live(size=size, overlap=OVERLAP)
        runs[size] = {"seconds": round(time.perf_counter() - t0, 2),
                      "rows": {r["qid"]: r for r in rows}}

    qids = list(runs[SIZES[0]]["rows"])
    head = "".join(f"{'d/kw/r@5 @' + str(s):>20}" for s in SIZES)
    print(f"\n{'qid':<5}{head}   moved")
    print("-" * 75)
    moved = []
    for qid in qids:
        cells, sig = [], set()
        for size in SIZES:
            r = runs[size]["rows"][qid]
            if not r["answerable"]:
                cells.append(f"{'unanswerable':>20}")
                continue
            cells.append(f"{r['dense_rank']}/{r['keyword_rank']}/"
                         f"{r['dense_recall']:.2f}".rjust(20))
            sig.add((r["dense_rank"], r["keyword_rank"], r["dense_recall"]))
        changed = len(sig) > 1
        if changed:
            moved.append(qid)
        print(f"{qid:<5}{''.join(cells)}   {'YES' if changed else ''}")
    print(f"\nquestions that moved: {moved or 'none'}")

    write_json("artifacts/week07_sweep.json", {
        "overlap": OVERLAP, "k": retrieve.K, "moved": moved,
        "runs": {str(s): {"seconds": runs[s]["seconds"],
                          "rows": list(runs[s]["rows"].values())}
                 for s in SIZES}})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
