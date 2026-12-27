#!/usr/bin/env python3
"""Probe for SYS-OVERRUN-CAUSE-ON-DONE. JOBDB_DIR selects the jobsdb
copy under test (pre/ = before the gate, OPS = after). Each case writes
through jobsdb.update on a temp register and asserts accept/refuse.
Run from PROJ: python3 work/sys-overrun-cause-on-done/probe.py
"""
import copy
import json
import os
import sys
import tempfile
import time

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
JOBDB_DIR = os.environ.get("JOBDB_DIR", OPS)
sys.path.insert(0, JOBDB_DIR)
import jobsdb  # noqa: E402
print("jobsdb_under_test", jobsdb.__file__)

CP = dict(scope="single",
          boundary="in scope: probe job; out of scope: everything else",
          reference="window census Dec 26",
          known_bad="overrun done without cause writes clean",
          live_shape="live register done jobs")
START = "2026-12-26T05:00:00-05:00"
CAUSE = "cpulock queue 9 min measured in probe log"


def job(**kw):
    j = dict(id="PROBE-1", type="ops", status="code-done", worker="probe",
             est_min=10, kind="system", started_at=START,
             finished_at="2026-12-26T05:30:00-05:00",  # actual 30 > est 10
             claim_proof=copy.deepcopy(CP),
             hold="probe hold naming the live blocker")
    j.update(kw)
    return j


def attempt(prev, mutate):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps(
        {"requests": [], "jobs": [prev] if prev is not None else []}
    ).encode())
    os.close(fd)
    try:
        jobsdb.update(lambda d: mutate(d) and None, path=path)
        after = json.load(open(path))["jobs"]
        return True, "", after[0] if after else None
    except ValueError as e:
        return False, str(e), None
    finally:
        os.unlink(path)


def enter(prev):
    return attempt(prev, lambda d: d["jobs"][0].update(status="done"))


fails = []


def chk(name, cond, msg=""):
    print(("PASS " if cond else "FAIL ") + name
          + ("" if cond else f"  {msg}"))
    if not cond:
        fails.append(name)


# Known-bad: overrun entering done, no cause / short cause.
for prev_status in ("code-done", "running", "scheduled", "held",
                    "waiting_blender_admission", "superseded"):
    ok, msg, _ = enter(job(status=prev_status))
    chk(f"overrun no cause from {prev_status} refuses naming excess",
        not ok and "PROBE-1" in msg and "overrun_cause" in msg
        and "20.0" in msg, msg)
ok, msg, _ = attempt(None, lambda d: d["jobs"].append(job(status="done")))
chk("new done overrun no cause refuses", not ok
    and "overrun_cause" in msg, msg)
for label, cause in (("short 11", "x" * 11), ("padded short", "  abc  "),
                     ("empty", ""), ("none", None), ("int", 42),
                     ("bool", True), ("list", [CAUSE]), ("dict", {"c": CAUSE})):
    ok, msg, _ = enter(job(overrun_cause=cause))
    chk(f"overrun cause {label} refuses", not ok
        and "overrun_cause" in msg, msg)

# Reference passes.
ok, msg, _ = enter(job(overrun_cause=CAUSE))
chk("overrun with measured cause passes", ok, msg)
ok, msg, _ = enter(job(overrun_cause="x" * 12))
chk("cause exactly 12 stripped chars passes", ok, msg)
ok, msg, _ = enter(job(finished_at="2026-12-26T05:10:00-05:00"))
chk("actual exactly est passes without cause", ok, msg)
ok, msg, _ = enter(job(finished_at="2026-12-26T05:09:00-05:00"))
chk("in-estimate passes without cause", ok, msg)
ok, msg, _ = enter(job(finished_at="2026-12-26T05:10:01-05:00"))
chk("one second over est refuses without cause", not ok
    and "overrun_cause" in msg, msg)

# Unmeasurable entering done: named, never silently in-estimate.
for label, kw in (("est missing", dict(est_min=None)),
                  ("est string", dict(est_min="10")),
                  ("est bool", dict(est_min=True)),
                  ("est zero", dict(est_min=0)),
                  ("est negative", dict(est_min=-5)),
                  ("est nan", dict(est_min=float("nan"))),
                  ("est inf", dict(est_min=float("inf")))):
    j = job(**kw)
    if kw["est_min"] is None:
        del j["est_min"]
    ok, msg, _ = enter(j)
    chk(f"{label} entering done refuses naming est_min",
        not ok and "est_min" in msg, msg)
j = job()
del j["started_at"]
ok, msg, _ = enter(j)
chk("started missing entering done refuses naming started",
    not ok and "started" in msg, msg)
ok, msg, _ = enter(job(started_at="whenever-ish"))
chk("started garbage entering done refuses naming started",
    not ok and "started" in msg, msg)
ok, msg, _ = enter(job(finished_at="whenever-ish"))
chk("finished garbage entering done refuses naming finished",
    not ok and "finished" in msg, msg)

# Legacy spellings / epoch shapes read like the consumers.
j = job()
del j["started_at"], j["finished_at"]
j.update(started=START, finished="2026-12-26T05:30:00-05:00")
ok, msg, _ = enter(j)
chk("legacy started/finished overrun refuses", not ok
    and "overrun_cause" in msg, msg)
epoch = jobsdb._finish_time({"finished_at": START})
ok, msg, _ = enter(job(started_at=epoch, finished_at=epoch + 1800))
chk("epoch start/finish overrun refuses", not ok
    and "overrun_cause" in msg, msg)

# Auto-stamp path: no finish, start an hour ago -> stamp now, overrun.
j = job(started_at=jobsdb._ny_iso(time.time() - 3600))
del j["finished_at"]
ok, msg, _ = enter(j)
chk("auto-stamped finish overrun refuses without cause",
    not ok and "overrun_cause" in msg, msg)
j = job(started_at=jobsdb._ny_iso(time.time() - 3600),
        overrun_cause=CAUSE)
del j["finished_at"]
ok, msg, after = enter(j)
chk("auto-stamped finish overrun with cause passes stamped",
    ok and after.get("finished_at_source")
    == jobsdb.FINISHED_AT_AUTO_SOURCE, msg or repr(after))

ok, msg, _ = attempt(
    job(), lambda d: d["jobs"][0].update(status="done", est_min=30))
chk("est raised in done edit does not erase overrun",
    not ok and "overrun_cause" in msg and "raised" in msg, msg)
ok, msg, _ = enter(job(est_min=30))
chk("est rebased while open honoured at done", ok, msg)

# History: legacy done overrun without cause, unrelated edit passes;
# weakening (cause removed / finish moved into overrun) refuses.
legacy = job(status="done")
ok, msg, _ = attempt(legacy, lambda d: d["jobs"][0].update(note="hi"))
chk("legacy done overrun unrelated edit passes", ok, msg)
with_cause = job(status="done", overrun_cause=CAUSE)
ok, msg, _ = attempt(with_cause,
                     lambda d: d["jobs"][0].pop("overrun_cause"))
chk("done overrun cause removal refuses", not ok
    and "overrun_cause" in msg, msg)
in_est = job(status="done", finished_at="2026-12-26T05:10:00-05:00")
ok, msg, _ = attempt(
    in_est, lambda d: d["jobs"][0].update(
        finished_at="2026-12-26T05:30:00-05:00"))
chk("done finish moved into overrun without cause refuses",
    not ok and "overrun_cause" in msg, msg)
ok, msg, _ = attempt(
    legacy, lambda d: d["jobs"][0].update(status="superseded"))
chk("done overrun to superseded passes (history)", ok, msg)
ok, msg, _ = attempt(
    job(status="running"),
    lambda d: d["jobs"][0].update(status="superseded"))
chk("running to superseded passes without cause", ok, msg)
for st in ("scheduled", "held", "running", "code-done",
           "waiting_blender_admission", "superseded"):
    ok, msg, _ = attempt(
        None, lambda d, s=st: d["jobs"].append(job(status=s)))
    chk(f"registering {st} overrun-shaped passes", ok, msg)

print("probe_failures", len(fails), fails)
sys.exit(1 if fails else 0)
