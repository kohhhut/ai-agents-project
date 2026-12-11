"""Break each free gate on purpose by feeding it a corrupted copy of the traces.

    cd labs/week10 && python starter/05_break_gates.py
"""
import copy, sys
sys.path.insert(0, "starter")
import test_harness as T
orig = copy.deepcopy(T.TRACES)
def run(name, mutate, test):
    T.TRACES[:] = copy.deepcopy(orig); mutate(T.TRACES)
    try: test(); print(f"{name}: still green (gate did NOT catch it)")
    except AssertionError as e: print(f"{name}: FAILS -> {str(e).splitlines()[0][:110]}")
    except Exception as e: print(f"{name}: {type(e).__name__} {e}")
def drop_date(ts): ts[0]["conditions"]["run_date"] = ""
def second_key(ts):
    t = next(t for t in ts if t["week"] == 9 and T.source_of(t) == "lab")
    t["conditions"]["settings"] = {"scale": "0.4"}
def silent(ts):
    for t in ts:
        if t["outcome"] != "ok":
            t["steps"] = [dict(s, ok=True) for s in t["steps"]]; t["notes"] = {k: v for k, v in (t.get("notes") or {}).items() if k not in ("checks_fired", "call_failures")}
run("traces carry conditions", drop_date, T.test_every_trace_carries_its_conditions)
run("one key set per week", second_key, T.test_condition_keys_are_consistent_within_a_week)
run("failures flag themselves", silent, T.test_failures_flag_themselves)
run("traces exist", lambda ts: ts.clear(), T.test_traces_exist)
