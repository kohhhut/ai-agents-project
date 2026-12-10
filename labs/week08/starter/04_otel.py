"""Homework: one run in OpenTelemetry spans, with a retry, a fallback, and
the gate all visible.

    python 04_otel.py

Faults: search times out on every call (3 retries, then the keyword
fallback), fees fails once and then succeeds (one retry). The gate pauses
the run and is then resumed in the same process with an approval, so the
submit node appears twice: once interrupted, once completed.

Spans go to an in-memory exporter and are written to
artifacts/week08_otel_spans.json, then printed as a tree.
"""
from __future__ import annotations

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import (
    InMemorySpanExporter)
from opentelemetry.trace import Status, StatusCode

import graph as g
import tools
from faults import FaultPlan
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.errors import GraphInterrupt
from langgraph.types import Command

from project.trace import write_json

exporter = InMemorySpanExporter()
provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(exporter))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("week08")


def traced(name, fn, kind):
    def wrapper(*args, **kwargs):
        with tracer.start_as_current_span(
                name, record_exception=False,
                set_status_on_exception=False) as span:
            span.set_attribute("kind", kind)
            try:
                out = fn(*args, **kwargs)
            except GraphInterrupt:
                # Not an error: the gate paused and the node will re-run.
                span.add_event("PAUSED at interrupt(), waiting for a person")
                raise
            except Exception as exc:
                span.record_exception(exc)
                span.set_status(Status(StatusCode.ERROR, type(exc).__name__))
                raise
            if kind == "node" and isinstance(out, dict):
                for ev in out.get("events", []):
                    span.add_event(ev)
            return out
    return wrapper


# Tool calls: each attempt is its own span, so retries are visible.
tools.search = traced("tool.search", tools.search, "tool")
tools.fees = traced("tool.fees", tools.fees, "tool")
tools.keyword_fallback = traced("tool.keyword_fallback (FALLBACK)",
                                tools.keyword_fallback, "tool")
# Graph nodes.
g.gather = traced("node.gather", g.gather, "node")
g.price = traced("node.price", g.price, "node")
g.draft = traced("node.draft", g.draft, "node")
g.submit = traced("node.submit (GATE)", g.submit, "node")


def main() -> int:
    plan = FaultPlan.parse("search:timeout@1.0,fees:flaky@1.0", seed=42)
    graph = g.build(plan, InMemorySaver())
    cfg = {"configurable": {"thread_id": "otel-RB-2026-0042"}}
    with tracer.start_as_current_span("request RB-2026-0042") as root:
        out = graph.invoke(g.initial("RB-2026-0042", "parking vignette"), cfg)
        root.add_event("gate paused: interrupt raised",
                       {"action": out["__interrupt__"][0].value["action"]})
        out = graph.invoke(Command(resume={"verdict": "approve",
                                           "by": "a.muller"}), cfg)
        root.set_attribute("submitted", bool(out.get("submitted")))

    spans = sorted(exporter.get_finished_spans(), key=lambda s: s.start_time)
    by_id = {s.context.span_id: s for s in spans}

    def depth(s):
        d = 0
        while s.parent is not None and s.parent.span_id in by_id:
            s, d = by_id[s.parent.span_id], d + 1
        return d

    rows = []
    for s in spans:
        status = s.status.status_code.name
        events = [e.name for e in s.events if e.name != "exception"]
        errors = [e.attributes.get("exception.type") for e in s.events
                  if e.name == "exception"]
        rows.append({"name": s.name, "depth": depth(s), "status": status,
                     "ms": round((s.end_time - s.start_time) / 1e6, 2),
                     "events": events, "errors": errors})
        print(f"{'  ' * depth(s)}{s.name:<38} {status:<6} "
              f"{','.join(errors) or ''} {'; '.join(events)}")
    write_json("artifacts/week08_otel_spans.json", {
        "faults": "search:timeout@1.0,fees:flaky@1.0", "seed": 42,
        "submitted": out.get("submitted"), "spans": rows})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
