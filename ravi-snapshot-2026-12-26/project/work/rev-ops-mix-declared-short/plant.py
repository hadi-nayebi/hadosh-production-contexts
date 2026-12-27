#!/usr/bin/env python3
"""Reviewer unseen plants for lane_short_declared_state + r_mix.
None of these shapes are in the builder probe/test table."""
import copy, os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import focus, drift_check as D

DECL = {"lane": "video", "since": "2026-12-26T13:30:39-05:00",
        "until": {"waiting_on_job": "LOCK-U3"},
        "reason": "no real video job exists; marginal audits are busywork"}

def reg(decl=DECL, extra_jobs=(), wait=None):
    jobs = [
        {"id": "DAILY-U3-C6", "kind": "video", "unit": "U3", "status": "done"},
        {"id": "LOCK-U3", "kind": "video", "type": "ops", "unit": "U3",
         "status": "held", "depends_on": ["DAILY-U3-C6"],
         "waiting_on": wait or {"who": "hadi", "since": "2026-12-26T07:33:00-05:00",
                                "delivered": ["DAILY-U3-C6"]}},
        {"id": "OPS-DECL", "kind": "system", "type": "ops", "unit": ["all"],
         "status": "done", "lane_short_declared": copy.deepcopy(decl)},
    ] + list(extra_jobs)
    return {"focus": {"unit": "U3", "allowed_units": ["U3", "U4"]}, "jobs": jobs}

def state(r):
    return focus.lane_short_declared_state(r)

cases = []
# 1 case-variant lane spelling
cases.append(("lane 'Video' case variant", state(reg({**DECL, "lane": "Video"})), None))
# 2 padded lane
cases.append(("lane ' video' padded", state(reg({**DECL, "lane": " video"})), None))
# 3 unhashable waiting_on_job
cases.append(("until id is a list", state(reg({**DECL, "until": {"waiting_on_job": ["LOCK-U3"]}})), None))
# 4 bool since
cases.append(("since True (bool)", state(reg({**DECL, "since": True})), None))
# 5 naive since, no offset
cases.append(("since naive no offset", state(reg({**DECL, "since": "2026-12-26T13:30:39"})), None))
# 6 since with Z suffix, past: valid ISO, accepted
cases.append(("since Z suffix past", bool(state(reg({**DECL, "since": "2026-12-26T18:30:39Z"}))), True))
# 7 reason exactly 12 chars: boundary accepted
cases.append(("reason exactly 12 chars", bool(state(reg({**DECL, "reason": "x" * 12}))), True))
# 8 reason 11 chars + padding spaces: stripped < 12 refused
cases.append(("reason padded to 11 real", state(reg({**DECL, "reason": "  " + "x" * 11 + "  "})), None))
# 9 malformed first declaration, valid second: valid wins
bad_first = {"id": "OPS-DECL-BAD", "kind": "system", "type": "ops", "unit": ["all"],
             "status": "done", "lane_short_declared": "prose"}
r = reg(extra_jobs=[bad_first]); r["jobs"] = [bad_first] + r["jobs"]
cases.append(("malformed first, valid second", state(r)["declared_by"], "OPS-DECL"))
# 10 until job waiting_on delivered ghost id
cases.append(("until delivered ghost",
              state(reg(wait={"who": "hadi", "since": "2026-12-26T07:33:00-05:00",
                              "delivered": ["GHOST-1"]})), None))
# 11 until job held but waiting_on who case variant
cases.append(("waiting who 'Hadi'",
              state(reg(wait={"who": "Hadi", "since": "2026-12-26T07:33:00-05:00",
                              "delivered": ["DAILY-U3-C6"]})), None))
# 12 declaration job done but no id: state returns, declared_by None (note names None)
r = reg(); del r["jobs"][2]["id"]
s = state(r)
cases.append(("declaring job has no id -> declared_by", s and s["declared_by"], None))

fails = 0
for name, got, want in cases:
    ok = got == want
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'} {name}: got {got!r} want {want!r}")

# live register: real product
import jobsdb
live = jobsdb.read()
s = focus.lane_short_declared_state(live)
print("live state:", s)
mix = [f for f in D.r_mix({"reg": live, "process_review": {}}) if f.get("subject") == "video"]
for f in mix:
    print("live MIX video:", f["severity"], "|", f["evidence"][:160], "|", f["order"][:120])
print("PLANTS", "PASS" if fails == 0 else f"FAIL {fails}", f"plants {len(cases)} bad {fails}")
sys.exit(1 if fails else 0)
