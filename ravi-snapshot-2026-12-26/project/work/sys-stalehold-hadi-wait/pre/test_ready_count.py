"""Ready-count test (DASH-READY-COUNT, Dec 25 2026).

07:08 dashboard strip printed Ready 0 beside a drift MIX finding naming
REV-U2-SPEC-RENDER-PROPS ready. Measured cause: snapshot skew, not the
ready definition -- the auditor's drift result predated the launch (job
scheduled, dependency code-done = ready), while the strip's register load
postdated it (job running, counted In progress 1/6, Review 2/3; the
committed 07:08 register, ops commit 4bdabe7, recomputes ready == []).
This test pins the definition so the shape can never silently break:
strip Ready = scheduled, in focus, every dependency finished
(done / code-done / superseded), any job type, review included.
Plain Python, seconds."""
import itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import constraint_panel as c
import focus

ok = []
def check(name, cond):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name)

def reg(jobs):
    return {"focus": {"unit": "U2", "allowed_units": ["U2", "U3"]}, "jobs": jobs}

# The 07:08 shape, both snapshots.
dep = {"id": "U2-SPEC-RENDER-PROPS", "type": "build", "unit": "U2", "status": "code-done"}
rev_sched = {"id": "REV-U2-SPEC-RENDER-PROPS", "type": "review", "unit": "U2",
             "status": "scheduled", "depends_on": ["U2-SPEC-RENDER-PROPS"]}
check("07:08 auditor snapshot: scheduled review, code-done dep -> Ready 1",
      c.ready(reg([dep, rev_sched])) == 1
      and [j["id"] for j in focus.ready_jobs(reg([dep, rev_sched]))]
          == ["REV-U2-SPEC-RENDER-PROPS"])
rev_run = dict(rev_sched, status="running")
check("07:08 strip snapshot: same review running -> Ready 0, In progress counts it",
      c.ready(reg([dep, rev_run])) == 0
      and c.stages(reg([dep, rev_run]))["in_progress"] == 1
      and c.stages(reg([dep, rev_run]))["review"] == 1)

# Mechanical enumeration: status x type x dependency status, in focus.
STATUSES = ["scheduled", "held", "running", "code-done", "done",
            "superseded", "waiting_blender_admission"]
TYPES = ["build", "review", "ops", "research", "publish", "render"]
DEP_ST = [None, "done", "code-done", "superseded", "running", "scheduled",
          "held", "waiting_blender_admission", "MISSING"]
FINISHED = {"done", "code-done", "superseded"}
bad = []
for st, ty, dst in itertools.product(STATUSES, TYPES, DEP_ST):
    jobs = []
    if dst not in (None, "MISSING"):
        jobs.append({"id": "U2-DEP", "type": "build", "unit": "U2", "status": dst})
    j = {"id": "U2-JOB", "type": ty, "unit": "U2", "status": st,
         "depends_on": [] if dst is None else ["U2-DEP"]}
    jobs.append(j)
    want = st == "scheduled" and (dst is None or dst in FINISHED)
    got = [x["id"] for x in focus.ready_jobs(reg(jobs))]
    if (got == ["U2-JOB"]) != want or c.ready(reg(jobs)) != len(got):
        bad.append((st, ty, dst, got))
check(f"enumeration status x type x dep-status ({len(STATUSES)*len(TYPES)*len(DEP_ST)} cases)",
      not bad)
if bad:
    print("  mismatches:", bad[:10])

# Focus dimension, hand-asserted (rank is the shared source).
def one(job):
    return c.ready(reg([job]))
base = {"id": "X-JOB", "type": "build", "status": "scheduled", "depends_on": []}
check("focus unit ready", one(dict(base, id="U2-JOB", unit="U2")) == 1)
check("allowed unit ready", one(dict(base, id="U3-JOB", unit="U3")) == 1)
check("out-of-focus unit never ready", one(dict(base, id="U5-JOB", unit="U5")) == 0)
check("explicit unit-neutral ready", one(dict(base, unit=[])) == 1)
check("unproven unit never ready (fail closed)", one(dict(base)) == 0)
check("held focus job never ready",
      one(dict(base, id="U2-JOB", unit="U2", hold="parked")) == 0)
check("two deps, one unfinished -> not ready",
      c.ready(reg([{"id": "U2-A", "unit": "U2", "status": "done"},
                   {"id": "U2-B", "unit": "U2", "status": "running"},
                   {"id": "U2-JOB", "unit": "U2", "status": "scheduled",
                    "depends_on": ["U2-A", "U2-B"]}])) == 0)
check("depends spelling read too",
      c.ready(reg([{"id": "U2-A", "unit": "U2", "status": "code-done"},
                   {"id": "U2-JOB", "unit": "U2", "status": "scheduled",
                    "depends": ["U2-A"]}])) == 1)

# SYS-READY-HELD-FIX (Dec 26 2026, auditor MIX 01:28): LOCK-U3 was named
# ready video. Live shape then: scheduled, deps done -- but waiting on
# Hadi's verdict, which no code read. waiting_on is never ready, whatever
# the status; malformed depends_on fails closed instead of crashing.
def ready_ids(jobs):
    return [x["id"] for x in focus.ready_jobs(reg(jobs))]
dep_done = {"id": "U3-DEP", "unit": "U3", "status": "done"}
lock = {"id": "LOCK-U3", "type": "ops", "unit": "U3", "status": "held",
        "waiting_on": "hadi", "depends_on": ["U3-DEP", "DAILY-U3-C2"]}
daily_c2 = {"id": "DAILY-U3-C2", "unit": "U3", "status": "scheduled"}
check("LOCK-U3 live shape (held, waiting_on hadi, unmet dep) not ready",
      ready_ids([dep_done, daily_c2, lock]) == ["DAILY-U3-C2"])
check("scheduled + waiting_on hadi + deps done -> not ready",
      ready_ids([dep_done, dict(lock, status="scheduled",
                                 depends_on=["U3-DEP"])]) == [])
check("held, no trigger, deps done -> not ready",
      ready_ids([dep_done, dict(lock, waiting_on=None,
                                 depends_on=["U3-DEP"])]) == [])
check("scheduled, unmet dep -> not ready",
      ready_ids([daily_c2, {"id": "U3-JOB", "unit": "U3",
                            "status": "scheduled",
                            "depends_on": ["DAILY-U3-C2"]}]) == ["DAILY-U3-C2"])
check("scheduled, deps done -> ready",
      ready_ids([dep_done, {"id": "U3-JOB", "unit": "U3",
                            "status": "scheduled",
                            "depends_on": ["U3-DEP"]}]) == ["U3-JOB"])
for bad_deps in (42, {"U3-DEP": 1}, [42], [None], True):
    check(f"malformed depends_on {bad_deps!r} not ready, no crash",
          ready_ids([dep_done, {"id": "U3-JOB", "unit": "U3",
                                "status": "scheduled",
                                "depends_on": bad_deps}]) == [])
check("comma-string depends_on still read",
      ready_ids([dep_done, {"id": "U3-JOB", "unit": "U3",
                            "status": "scheduled",
                            "depends_on": "U3-DEP"}]) == ["U3-JOB"])

# SYS-FUTURE-STAMP-CLEANUP (Dec 26 2026): a dependency stamped finished
# in the future (UTC clock labelled -05:00) is not finished, whatever
# its status; dependents must not read ready, triggers must not fire,
# and a daily chain on it is live, not ready. Past/no stamp stays done.
import datetime, time
from zoneinfo import ZoneInfo
def iso_at(epoch):
    return datetime.datetime.fromtimestamp(
        epoch, ZoneInfo("America/New_York")).isoformat()
now = time.time()
job_dep = {"id": "U3-JOB", "unit": "U3", "status": "scheduled",
           "depends_on": ["U3-DEP"]}
for field in ("finished_at", "finished", "closed_at"):
    fut = dict(dep_done, **{field: iso_at(now + 3600)})
    check(f"future {field} dep -> not ready",
          ready_ids([fut, job_dep]) == [])
check("future epoch finished_at dep -> not ready",
      ready_ids([dict(dep_done, finished_at=now + 3600), job_dep]) == [])
check("code-done dep with future finish -> not ready",
      ready_ids([dict(dep_done, status="code-done",
                      finished_at=iso_at(now + 3600)), job_dep]) == [])
check("past finished_at dep -> ready",
      ready_ids([dict(dep_done, finished_at=iso_at(now - 3600)),
                 job_dep]) == ["U3-JOB"])
check("finish inside 5-min skew -> ready",
      ready_ids([dict(dep_done, finished_at=iso_at(now + 60)),
                 job_dep]) == ["U3-JOB"])
trig_job = {"id": "U3-DAILY", "unit": "U3", "status": "held",
            "trigger": {"job": "U3-DEP", "condition": "job_done"}}
fut = dict(dep_done, finished_at=iso_at(now + 3600))
check("job_done trigger on future-done target unmet",
      focus.trigger_state(trig_job, reg([fut, trig_job]))["state"]
      == "unmet")
check("job_done trigger on past-done target met",
      focus.trigger_state(
          trig_job,
          reg([dict(dep_done, finished_at=iso_at(now - 60)),
               trig_job]))["state"] == "met")
chain = focus.daily_chain(
    {"id": "U3-DAILY", "status": "scheduled", "depends_on": ["U3-DEP"]},
    reg([fut]), now=now)
check("daily chain on future-done dep is live, waiting on it",
      chain["state"] == "live" and chain["waiting"] == ["U3-DEP"])

print(f"{sum(ok)}/{len(ok)} checks")
sys.exit(0 if all(ok) else 1)
