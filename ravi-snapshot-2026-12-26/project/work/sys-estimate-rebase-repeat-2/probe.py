#!/usr/bin/env python3
"""Known-bad / after probe for SYS-ESTIMATE-REBASE-REPEAT-2.

Chunk+round redo (U3-REBIND-C03-BEAD-2) must key with its chunk
siblings (U3-REBIND-C05-BEAD) so a stale est is refused by name.
Run from OPS: python3 ~/workspace/projects/section-zero-blender/work/sys-estimate-rebase-repeat-2/probe.py
"""
import copy, json, os, sys, tempfile
from datetime import datetime, timedelta, timezone

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

CP = dict(scope="single",
          boundary="in scope: probe job; out of scope: everything else",
          reference="U3-REBIND-C03-BEAD est 30 after C01 actual 37.4",
          known_bad="stale chunk+round sibling launched unnamed",
          live_shape="live jobs.json families x est vs actual")
T0 = datetime(2026, 12, 26, 3, 0, tzinfo=timezone(timedelta(hours=-5)))


def ts(m):
    return (T0 + timedelta(minutes=m)).isoformat()


def job(**kw):
    j = dict(id="U3-REBIND-C03-BEAD", type="build", status="scheduled",
             worker="probe", kind="video", started_at=ts(0), est_min=30,
             long_reason="one honest binding session, queues included",
             claim_proof=copy.deepcopy(CP),
             code_done=dict(derived=[], derived_none="probe",
                            hostile=[], hostile_na="probe"),
             hold="probe hold reason")
    j.update(kw)
    return j


SIB = job(id="U3-REBIND-C01-BEAD", status="done", est_min=15,
          started_at=ts(0), finished_at=ts(37.4))

fails = []


def chk(label, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + label, detail)
    if not ok:
        fails.append(label)


for a, b in [("U3-REBIND-C01-BEAD-2", "U3-REBIND-C05-BEAD"),
             ("U3-REBIND-C1-BEAD-3", "U3-REBIND-C03-BEAD"),
             ("DAILY-U3-C1-2", "DAILY-U3-C2"),
             ("SYS-FOO", "SYS-FOO-2")]:
    chk(f"family {a} == {b}",
        jobsdb.estimate_family(a) == jobsdb.estimate_family(b),
        f"{jobsdb.estimate_family(a)} vs {jobsdb.estimate_family(b)}")
for a, b in [("U3-REBIND-C01-BEAD-2", "REV-U3-REBIND-C03-BEAD"),
             ("U3-REBIND-C01-BEAD-2", "U4-REBIND-C03-BEAD"),
             ("DAILY-U3-C6-CHUNK", "DAILY-U3-C5")]:
    chk(f"family {a} != {b}",
        jobsdb.estimate_family(a) != jobsdb.estimate_family(b),
        f"{jobsdb.estimate_family(a)} vs {jobsdb.estimate_family(b)}")

# Stale chunk+round candidate: predicate names it, register refuses.
cand = job(id="U3-REBIND-C03-BEAD-2")
p = jobsdb.estimate_rebase_problem(cand, [SIB, cand])
chk("stale chunk+round candidate named by predicate", p is not None,
    str(p)[:160])
fd, path = tempfile.mkstemp(suffix=".json")
os.write(fd, json.dumps({"requests": [], "jobs": [SIB]}).encode())
os.close(fd)
try:
    jobsdb.update(lambda d: d["jobs"].append(job(id="U3-REBIND-C03-BEAD-2")),
                  path=path)
    chk("registering stale chunk+round refused by name", False, "accepted")
except ValueError as e:
    chk("registering stale chunk+round refused by name",
        "estimate-rebase" in str(e), str(e)[:200])
finally:
    os.unlink(path)
# Rebased chunk+round candidate registers clean (reference).
fd, path = tempfile.mkstemp(suffix=".json")
os.write(fd, json.dumps({"requests": [], "jobs": [SIB]}).encode())
os.close(fd)
try:
    jobsdb.update(
        lambda d: d["jobs"].append(job(id="U3-REBIND-C03-BEAD-2",
                                       est_min=38)),
        path=path)
    chk("rebased chunk+round registers clean", True)
except ValueError as e:
    chk("rebased chunk+round registers clean", False, str(e)[:200])
finally:
    os.unlink(path)

print(f"\n{len(fails)} FAIL" if fails else "\nPROBE PASS")
sys.exit(1 if fails else 0)
