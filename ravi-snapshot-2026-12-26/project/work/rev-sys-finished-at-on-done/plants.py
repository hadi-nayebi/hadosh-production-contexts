#!/usr/bin/env python3
"""Reviewer plants for SYS-FINISHED-AT-ON-DONE, beyond builder catalogue.
Scratch registers only, via jobsdb.update(path=...)."""
import copy, json, os, sys, tempfile, time
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

CP = dict(scope="single", boundary="in scope: probe; out of scope: rest",
          reference="reference case named", known_bad="known bad case named", live_shape="live shape named")
START = "2026-12-26T05:00:00-05:00"
FINISH = "2026-12-26T05:30:00-05:00"


def job(**kw):
    j = dict(id="PROBE-1", type="ops", status="scheduled", worker="probe",
             est_min=5, kind="system", started_at=START,
             claim_proof=copy.deepcopy(CP),
             hold="probe hold naming the live blocker")
    j.update(kw)
    return j


def attempt(prev, mutate):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps(
        {"requests": [], "jobs": [prev] if prev else []}).encode())
    os.close(fd)
    try:
        jobsdb.update(lambda d: mutate(d) and None, path=path)
        after = json.load(open(path))["jobs"]
        return True, "", after[0] if after else None
    except ValueError as e:
        return False, str(e)[:160], None
    finally:
        os.unlink(path)


def show(name, res):
    ok, msg, after = res
    fin = after.get("finished_at") if after else None
    src = after.get("finished_at_source") if after else None
    print(f"{name}: accepted={ok} finished_at={fin!r} source={src!r} {msg}")


# 1 legacy done absent -> add garbage finished_at, staying done
show("legacy-done-add-garbage", attempt(
    job(status="done"),
    lambda d: d["jobs"][0].update(finished_at="whenever-ish")))
# 2 legacy done absent -> unrelated edit
show("legacy-done-unrelated", attempt(
    job(status="done"),
    lambda d: d["jobs"][0].update(note="touched")))
# 3 done valid hand stamp -> move it, no marker (correction path)
show("hand-stamp-move", attempt(
    job(status="done", finished_at=FINISH),
    lambda d: d["jobs"][0].update(
        finished_at="2026-12-26T05:45:00-05:00")))
# 4 auto-stamp -> move + tweak marker same edit
show("auto-stamp-move-marker-tweak", attempt(
    job(status="done", finished_at=FINISH,
        finished_at_source=jobsdb.FINISHED_AT_AUTO_SOURCE),
    lambda d: d["jobs"][0].update(
        finished_at="2026-12-26T05:45:00-05:00",
        finished_at_source="auto-stamp: corrected by hand")))
# 5 entering done with legacy `finished` spelling only
show("enter-done-finished-only", attempt(
    job(status="running", finished=FINISH),
    lambda d: d["jobs"][0].update(status="done")))
# 6 new done with closed_at only
show("new-done-closed-only", attempt(
    None, lambda d: d["jobs"].append(
        job(status="done", closed_at=FINISH))))
# 7 reopen: done valid -> running (keep finish) then done again
ok, msg, after = attempt(
    job(status="done", finished_at=FINISH),
    lambda d: d["jobs"][0].update(status="running"))
print("reopen-step1:", ok, msg)
if ok:
    show("reopen-reclose-keeps-old-finish", attempt(
        after, lambda d: d["jobs"][0].update(status="done")))
# 8 done valid -> superseded + drop finish, then -> done (two-step shed)
ok, msg, after = attempt(
    job(status="done", finished_at=FINISH),
    lambda d: (d["jobs"][0].update(status="superseded"),
               d["jobs"][0].pop("finished_at")))
print("shed-step1:", ok, msg)
if ok:
    show("shed-reclose-autostamp", attempt(
        after, lambda d: d["jobs"][0].update(status="done")))
# 9 boundary: finish exactly now+300s and now+301s entering done
for delta in (300, 301):
    show(f"future-boundary+{delta}", attempt(
        job(status="running",
            finished_at=jobsdb._ny_iso(time.time() + delta)),
        lambda d: d["jobs"][0].update(status="done")))
# 10 batch atomicity: one good transition + one garbage new done
def batch(d):
    d["jobs"][0].update(status="done")
    d["jobs"].append(job(id="PROBE-2", status="done",
                         finished_at="garbage"))
fd, path = tempfile.mkstemp(suffix=".json")
os.write(fd, json.dumps({"requests": [], "jobs": [job()]}).encode())
os.close(fd)
try:
    jobsdb.update(batch, path=path)
    print("batch-atomic: accepted (BAD)")
except ValueError as e:
    after = json.load(open(path))["jobs"]
    print("batch-atomic: refused;", "jobs on disk:", len(after),
          "first status:", after[0]["status"],
          "first finished_at:", after[0].get("finished_at"))
finally:
    os.unlink(path)
