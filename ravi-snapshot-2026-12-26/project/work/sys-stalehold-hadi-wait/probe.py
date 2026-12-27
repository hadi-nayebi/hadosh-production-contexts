"""Known-bad / after probe for SYS-STALEHOLD-HADI-WAIT.

Run from OPS. Prints PASS/FAIL per case; exit 0 only when every case
behaves as the job requires:
- LOCK-U3 live shape (held, deps done, waiting_on prose "hadi") fires
  STALEHOLD (the known-bad: a real Hadi wait the rule cannot name).
- The same job with the structured blocker is silent.
- A malformed structured blocker fires STALEHOLD by name.
- jobsdb refuses a malformed waiting_on by name on write, accepts the
  well-formed one, and refuses entering running while waiting.
- Dashboard counts the structured wait as waiting on Hadi.
"""
import copy
import json
import os
import sys
import tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
os.chdir(OPS)

import dashboard  # noqa: E402
import drift_check as D  # noqa: E402
import jobsdb  # noqa: E402

NOW = 1798300000.0
WAIT = {"who": "hadi", "since": "2026-12-26T07:33:00-05:00",
        "delivered": ["DAILY-U3-C6"]}


def reg(waiting_on):
    jobs = [
        {"id": "DAILY-U3-C6", "status": "done", "unit": "U3"},
        {"id": "LOCK-U3", "status": "held", "unit": "U3", "type": "ops",
         "est_min": 5, "depends_on": ["DAILY-U3-C6"],
         "hold": "Waits on Hadi watching the joined film and locking",
         "waiting_on": waiting_on},
    ]
    return {"focus": {"unit": "U3", "allowed_units": ["U3", "U4"]},
            "requests": [], "jobs": jobs}


def stale(r):
    return [f["subject"] for f in D.r_stale_hold(
        {"reg": r, "render": {}, "now": NOW})]


cases = []


def case(label, got, want):
    cases.append((label, got, want))


case("prose waiting_on fires STALEHOLD", stale(reg("hadi")), ["LOCK-U3"])
case("structured waiting_on silent", stale(reg(copy.deepcopy(WAIT))), [])
bad = dict(WAIT, delivered=["NOPE"])
case("malformed delivered fires by name", stale(reg(bad)), ["LOCK-U3"])
case("dashboard counts structured wait",
     dashboard.register_totals(reg(copy.deepcopy(WAIT)))[1]
     ["waiting-on-hadi"], 1)
case("dashboard does not count prose wait",
     dashboard.register_totals(reg("hadi"))[1]["waiting-on-hadi"], 0)


def write(r, mutate):
    fd, path = tempfile.mkstemp(suffix=".json", dir="/tmp")
    with os.fdopen(fd, "w") as fh:
        json.dump(r, fh)
    try:
        jobsdb.update(mutate, path=path)
        return "accepted"
    except ValueError as e:
        return f"refused: {e}"
    finally:
        os.unlink(path)


def set_wait(value):
    def fn(d):
        for j in d["jobs"]:
            if j["id"] == "LOCK-U3":
                j["waiting_on"] = value
    return fn


case("jobsdb accepts well-formed waiting_on",
     write(reg("hadi"), set_wait(copy.deepcopy(WAIT))), "accepted")
r = write(reg(copy.deepcopy(WAIT)), set_wait("hadi"))
case("jobsdb refuses editing waiting_on into prose by name",
     r.startswith("refused:") and "waiting_on" in r, True)
r = write(reg("hadi"), lambda d: d["jobs"][1].update(
    hold="Waits on Hadi watching the joined film, updated note"))
case("grandfathered prose passes unrelated edit (STALEHOLD fires)",
     r, "accepted")
def to_running(d):
    for j in d["jobs"]:
        if j["id"] == "LOCK-U3":
            j.update(status="running", worker="probe-worker",
                     started_at="2026-12-26T11:00:00-05:00",
                     kind="video",
                     claim_proof={"scope": "single",
                                  "boundary": "probe; out of scope: rest",
                                  "reference": "r", "known_bad": "k",
                                  "live_shape": "l"})


r = write(reg(copy.deepcopy(WAIT)), to_running)
case("jobsdb refuses entering running while waiting",
     r.startswith("refused:") and "waiting_on" in r, True)

fails = 0
for label, got, want in cases:
    ok = got == want
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'} {label}: got {got!r} want {want!r}")
print(f"probe: {len(cases) - fails} passed, {fails} failed")
sys.exit(1 if fails else 0)
