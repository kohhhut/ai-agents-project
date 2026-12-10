"""Ask the memory store one question, as the agent would.

    python -m app.run --subject "A. Muller" "How do I register a new address?"

Prints the passages MemoryStore.search returns: the subject's own facts and
the commune documents, ranked together by dense retrieval (week 7).
"""

from __future__ import annotations

import argparse
import time

from .memory import MemoryStore


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", required=True)
    ap.add_argument("-k", type=int, default=5)
    ap.add_argument("query")
    args = ap.parse_args()

    store = MemoryStore.load()
    t0 = time.perf_counter()
    hits = store.search(args.subject, args.query, k=args.k)
    ms = (time.perf_counter() - t0) * 1000
    for n, hit in enumerate(hits, 1):
        print(f"  {n}. {hit[:150]}")
    print(f"memory.search(subject={args.subject!r}, k={args.k}) "
          f"in {ms:.0f} ms: {len(hits)} hits")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
