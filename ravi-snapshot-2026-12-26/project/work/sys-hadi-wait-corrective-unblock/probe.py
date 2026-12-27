#!/usr/bin/env python3
"""Known-bad probe for SYS-HADI-WAIT-CORRECTIVE-UNBLOCK.

Registers probe jobs into a temp register through jobsdb.update and
asserts accept / refuse-by-name. Run from PROJ:
  python3 work/sys-hadi-wait-corrective-unblock/probe.py
Known-bad (pre-fix gate): PROBE_JOBSDB_DIR=work/sys-hadi-wait-corrective-unblock/pre
  python3 work/sys-hadi-wait-corrective-unblock/probe.py
"""
import copy, json, os, sys, tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
_pre = os.environ.get("PROBE_JOBSDB_DIR")
if _pre:
    sys.path.insert(0, os.path.abspath(_pre))
import jobsdb
print("jobsdb from:", jobsdb.__file__)

CP = dict(scope="single",
          boundary="in scope: probe job; out of scope: everything else",
          reference="live SYS-DAILIES-HADI-WAIT shape",
          known_bad="corrective job depending on LOCK-U3 accepted",
          live_shape="live jobs.json waiting_on census")


def job(**kw):
    j = dict(id="PROBE-1", type="build", status="scheduled", kind="system",
             est_min=5, claim_proof=copy.deepcopy(CP), depends_on=[])
    j.update(kw)
    return j


BASE = [
    job(id="LOCK-U3", type="ops", kind="video", status="held",
        waiting_on="hadi", hold="Waits on Hadi watching the joined film."),
    job(id="OTHER-HELD", status="held",
        hold="Parked until its unit turn comes round."),
    job(id="DONE-LOCK", type="ops", kind="video", status="done",
        waiting_on="hadi", finished_at="2026-12-26T09:00:00-05:00",
        started_at="2026-12-26T08:00:00-05:00"),
    job(id="MID-1", depends_on=["LOCK-U3"]),
]
CORR = {"rule": "DAILIES", "waiting_on_job": "LOCK-U3"}

fails = []


def chk(name, cond, msg=""):
    print(("PASS " if cond else "FAIL ") + name
          + ("" if cond else f"  {msg}"))
    if not cond:
        fails.append(name)


def attempt(new):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": BASE}).encode())
    os.close(fd)
    try:
        jobsdb.update(lambda d: d["jobs"].append(copy.deepcopy(new)),
                      path=path)
        return True, ""
    except ValueError as e:
        return False, str(e)
    finally:
        os.unlink(path)


CASES = [
    ("corrective depends on waiting lock refuses",
     job(corrects_finding=dict(CORR), depends_on=["LOCK-U3"]), False),
    ("corrective with no lock dependency accepts",
     job(corrects_finding=dict(CORR), depends_on=[]), True),
    ("corrective transitive via MID-1 refuses",
     job(corrects_finding=dict(CORR), depends_on=["MID-1"]), False),
    ("film job depending on lock accepts",
     job(kind="video", depends_on=["LOCK-U3"]), True),
    ("unrelated system job depending on lock accepts",
     job(depends_on=["LOCK-U3"]), True),
    ("corrective naming done lock, depending on it, accepts",
     job(corrects_finding={"rule": "DAILIES",
                           "waiting_on_job": "DONE-LOCK"},
         depends_on=["DONE-LOCK"]), True),
    ("corrective naming other-held (not waiting) refuses",
     job(corrects_finding={"rule": "DAILIES",
                           "waiting_on_job": "OTHER-HELD"},
         depends_on=["OTHER-HELD"]), False),
    ("corrective comma-string dependency refuses",
     job(corrects_finding=dict(CORR), depends_on="LOCK-U3"), False),
    ("corrective padded dependency refuses",
     job(corrects_finding=dict(CORR), depends_on=[" LOCK-U3 "]), False),
]
for name, new, want in CASES:
    ok, msg = attempt(new)
    chk(name, ok == want and (want or "corrective" in msg), msg[:200])

BAD_FIELDS = [
    ("string field", "DAILIES"),
    ("list field", []),
    ("empty dict", {}),
    ("missing waiting_on_job", {"rule": "DAILIES"}),
    ("missing rule", {"waiting_on_job": "LOCK-U3"}),
    ("extra key", dict(CORR, extra=1)),
    ("rule not text", {"rule": 42, "waiting_on_job": "LOCK-U3"}),
    ("rule empty", {"rule": "", "waiting_on_job": "LOCK-U3"}),
    ("rule padded", {"rule": " DAILIES ", "waiting_on_job": "LOCK-U3"}),
    ("waiting padded", {"rule": "DAILIES",
                        "waiting_on_job": " LOCK-U3 "}),
    ("waiting missing job", {"rule": "DAILIES",
                             "waiting_on_job": "NOPE-1"}),
    ("waiting self", {"rule": "DAILIES", "waiting_on_job": "PROBE-1"}),
    ("waiting unhashable", {"rule": "DAILIES",
                            "waiting_on_job": ["LOCK-U3"]}),
    ("field None", None),
    ("field True", True),
]
for label, field in BAD_FIELDS:
    ok, msg = attempt(job(corrects_finding=field, depends_on=[]))
    chk(f"malformed corrects_finding {label} refuses",
        not ok and "corrective" in msg, msg[:200])

for label, deps in [("int", 42), ("list with int", [42]),
                    ("dict", {"LOCK-U3": 1}), ("list with list",
                                                 [["LOCK-U3"]])]:
    ok, msg = attempt(job(corrects_finding=dict(CORR), depends_on=deps))
    chk(f"corrective malformed depends_on {label} refuses",
        not ok and "corrective" in msg, msg[:200])

print(f"PROBE PASS {len(CASES) + len(BAD_FIELDS) + 4 - len(fails)} "
      f"FAIL {len(fails)}")
sys.exit(1 if fails else 0)
