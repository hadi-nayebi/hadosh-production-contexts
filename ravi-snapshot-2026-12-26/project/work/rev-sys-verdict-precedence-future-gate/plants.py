"""Reviewer own plants for REV-SYS-VERDICT-PRECEDENCE-FUTURE-GATE.
Run from OPS under cpulock. Scratch registers only."""
import json, math, os, sys, tempfile
sys.path.insert(0, os.getcwd())
import jobsdb as J
import throughput as T

VALID = "2026-12-25T06:10:00-05:00"
fails = 0
def chk(ok, name, extra=""):
    global fails
    print(("PASS " if ok else "FAIL ") + name + (f"  {extra}" if extra and not ok else ""))
    fails += 0 if ok else 1

def reg(jobs):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "jobs.json")
    with open(p, "w") as f:
        json.dump({"requests": [], "jobs": jobs}, f)
    assert os.stat(p).st_ino != os.stat("jobs.json").st_ino
    return p

def attempt(p, fn):
    try:
        J.update(fn, path=p); return None
    except Exception as e:
        return str(e)

base = {"id": "A", "type": "build", "status": "done", "finished_at": VALID}

# 1. wrong-type / non-finite shadowed garbage in fields builder did not plant
for field, value in [("closed_at", ["soon"]), ("finished", {"t": 1}),
                     ("closed_at", math.nan), ("closed_at", True),
                     ("created", "soon"), ("registered_at", False),
                     ("slot_acquired", "soon"), ("created_at", [VALID])]:
    p = reg([dict(base)])
    msg = attempt(p, lambda d, f=field, v=value:
                  [j.__setitem__(f, v) for j in d["jobs"]] and d)
    after = json.load(open(p))["jobs"][0]
    chk(msg is not None and "A:" in msg and field in msg
        and after.get(field) != value,
        f"set {field}={value!r} beside valid finished_at refused by name, "
        f"nothing persisted", msg)

# 2. batch atomicity: one garbage shadow in a two-job edit persists neither
p = reg([dict(base), {"id": "B", "type": "build", "status": "done",
                      "finished_at": VALID}])
def batch(d):
    d["jobs"][0]["note"] = "should not persist"
    d["jobs"][1]["closed_at"] = "soon"
    return d
msg = attempt(p, batch)
after = json.load(open(p))["jobs"]
chk(msg is not None and "B:" in msg and "note" not in after[0]
    and "closed_at" not in after[1],
    "batch with one shadowed garbage refuses atomically", msg)

# 3. builder named limit, verified: PRE-EXISTING garbage closed_at beside
#    valid finished_at, entering done (history, not a set)
p = reg([{"id": "A", "type": "ops", "status": "running", "kind": "system",
          "started_at": "2026-12-25T06:00:00-05:00",
          "finished_at": VALID, "closed_at": "soon"}])
msg = attempt(p, lambda d: [j.__setitem__("status", "done")
                            for j in d["jobs"]] and d)
print(f"NOTE pre-existing garbage closed_at entering done: msg={msg!r}")
chk(msg is None, "named limit holds as stated (pre-existing passes)", msg)

# 4. read precedence: throughput.t_finish vs jobsdb._finish_time agree
for fields in [{"finished_at": VALID, "finished": "soon"},
               {"finished_at": False, "finished": VALID},
               {"finished_at": VALID, "closed_at": "soon"},
               {"finished_at": "soon", "finished": VALID},
               {"finished_at": 0, "finished": VALID},
               {"closed_at": VALID}, {}]:
    chk(T.t_finish(dict(fields)) == J._finish_time(dict(fields)),
        f"read precedence agrees {fields}",
        f"{T.t_finish(dict(fields))} vs {J._finish_time(dict(fields))}")

# 5. independent live census
d = json.load(open("jobs.json"))
garbage = []
pairs = 0
for j in d["jobs"]:
    for f in J.TIME_FIELDS:
        v = j.get(f)
        if v in (None, "", 0) and not isinstance(v, bool):
            continue
        if J._stamp_epoch(v) is None:
            garbage.append((j["id"], f, repr(v)))
    fin = [j.get(f) for f in ("finished_at", "finished", "closed_at")]
    ok = [J._stamp_epoch(v) is not None for v in fin
          if v not in (None, "", 0) or isinstance(v, bool)]
    if any(ok) and not all(ok):
        pairs += 1
print(f"CENSUS jobs={len(d['jobs'])} garbage={len(garbage)} {garbage[:5]} "
      f"valid+garbage finish pairs={pairs}")
chk(not garbage and pairs == 0, "live census: no garbage, no mixed pairs")

print("ALL PASS" if fails == 0 else f"FAILED {fails}")
sys.exit(1 if fails else 0)
