"""SYS-VERDICT-PRECEDENCE-FUTURE-GATE hostile/history probes.
Run from OPS: python3 ~/workspace/projects/section-zero-blender/work/sys-verdict-precedence-future-gate/probe.py
Scratch registers only; live register untouched."""
import json, os, sys, tempfile
sys.path.insert(0, os.getcwd())
import jobsdb as J

VALID = "2026-12-25T06:10:00-05:00"
fails = 0
def chk(ok, name, extra=""):
    global fails
    print(("PASS " if ok else "FAIL ") + name + (f"  {extra}" if extra and not ok else ""))
    fails += 0 if ok else 1

def reg(jobs):
    p = os.path.join(tempfile.mkdtemp(), "jobs.json")
    json.dump({"requests": [], "jobs": jobs}, open(p, "w"))
    return p

def attempt(p, fn):
    try:
        J.update(fn, path=p)
        return None
    except Exception as e:
        return str(e)

base = {"id": "A", "type": "build", "status": "done", "finished_at": VALID}

# 1. setting shadowed garbage on an EXISTING done job refuses by name,
#    nothing persisted
for field, value in [("finished", "soon"), ("finished", False),
                     ("closed_at", "soon"), ("queued_at", "soon"),
                     ("started_at", False)]:
    p = reg([dict(base)])
    msg = attempt(p, lambda d, f=field, v=value:
                  [j.__setitem__(f, v) for j in d["jobs"]] and d)
    after = json.load(open(p))["jobs"][0]
    chk(msg is not None and "A:" in msg and field in msg
        and after.get(field) != value,
        f"existing job: set {field}={value!r} beside valid finished_at "
        f"refused by name, nothing persisted", msg)

# 2. pre-existing valid+garbage pair is history: unrelated edit passes,
#    check-side naming sees it, correcting it passes, re-garbaging refuses
p = reg([dict(base, finished="soon")])
msg = attempt(p, lambda d: [j.__setitem__("note", "unrelated")
                            for j in d["jobs"]] and d)
chk(msg is None, "pre-existing valid+garbage: unrelated edit passes", msg)
issues = J.timestamp_order_issues(json.load(open(p)))
chk(any("finished='soon'" in i for i in issues),
    "pre-existing valid+garbage: timestamp_order_issues names it", issues)
msg = attempt(p, lambda d: [j.__setitem__("finished", "later")
                            for j in d["jobs"]] and d)
chk(msg is not None and "finished" in msg,
    "pre-existing garbage changed to other garbage refused by name", msg)
msg = attempt(p, lambda d: [j.pop("finished") for j in d["jobs"]] and d)
chk(msg is None, "correcting pre-existing garbage (removing it) passes", msg)

# 3. absent placeholders beside valid still accepted (not garbage)
for field, value in [("finished", ""), ("finished", None), ("finished", 0)]:
    p = reg([dict(base)])
    msg = attempt(p, lambda d, f=field, v=value:
                  [j.__setitem__(f, v) for j in d["jobs"]] and d)
    chk(msg is None, f"existing job: {field}={value!r} placeholder accepted", msg)

# 4. reading precedence unchanged: shadowed garbage does not move the
#    read instant (history reads exactly as throughput reads it)
j = dict(base, finished="soon")
chk(J._finish_time(j) == J._finish_time(dict(base)),
    "read precedence: valid finished_at + garbage finished reads valid instant")
j = {"finished_at": False, "finished": VALID}
chk(J._finish_time(j) == J._finish_time({"finished": VALID}),
    "read precedence: False finished_at falls through to valid finished")

print("ALL PASS" if fails == 0 else f"FAILED {fails}")
sys.exit(1 if fails else 0)
