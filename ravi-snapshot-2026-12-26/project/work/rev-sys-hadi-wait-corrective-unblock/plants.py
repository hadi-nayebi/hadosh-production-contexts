#!/usr/bin/env python3
"""Reviewer unseen-spelling plants for REV-SYS-HADI-WAIT-CORRECTIVE-UNBLOCK.
Shapes the builder's probe/test do not contain, through the real
jobsdb.update write edge on a temp register. Run from PROJ:
  python3 work/rev-sys-hadi-wait-corrective-unblock/plants.py
"""
import copy, json, os, sys, tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

CP = dict(scope="single",
          boundary="in scope: plant job; out of scope: everything else",
          reference="live SYS-DAILIES-HADI-WAIT shape",
          known_bad="corrective job depending on LOCK-U3 accepted",
          live_shape="live jobs.json waiting_on census")


def job(**kw):
    j = dict(id="PLANT-1", type="build", status="scheduled",
             kind="system", est_min=5, claim_proof=copy.deepcopy(CP),
             depends_on=[])
    j.update(kw)
    return j


BASE = [
    job(id="LOCK-U3", type="ops", kind="video", status="held",
        waiting_on="hadi", hold="Waits on Hadi watching the joined film."),
    job(id="MID-1", depends_on=["LOCK-U3"]),
]
CORR = {"rule": "DAILIES", "waiting_on_job": "LOCK-U3"}
fails = []


def attempt(new, base=BASE):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": base}).encode())
    os.close(fd)
    try:
        jobsdb.update(lambda d: d["jobs"].append(copy.deepcopy(new)),
                      path=path)
        return True, ""
    except ValueError as e:
        return False, str(e)
    finally:
        os.unlink(path)


def chk(name, cond, msg=""):
    print(("PASS " if cond else "FAIL ") + name
          + ("" if cond else f"  {msg[:220]}"))
    if not cond:
        fails.append(name)


CASES = [
    ("camelCase waitingOnJob key refuses",
     job(corrects_finding={"rule": "DAILIES",
                           "waitingOnJob": "LOCK-U3"}), False),
    ("lowercase waiting_on_job lock-u3 refuses",
     job(corrects_finding={"rule": "DAILIES",
                           "waiting_on_job": "lock-u3"}), False),
    ("NBSP-padded dependency refuses as reaching",
     job(corrects_finding=dict(CORR),
         depends_on=["LOCK-U3 "]), False),
    ("semicolon-joined dependency refuses unknown",
     job(corrects_finding=dict(CORR),
         depends_on="LOCK-U3;MID-1"), False),
    ("zero-width rule still declares, dependency refuses",
     job(corrects_finding={"rule": "DAILIES​",
                           "waiting_on_job": "LOCK-U3"},
         depends_on=["LOCK-U3"]), False),
    ("empty-string dependency refuses unknown",
     job(corrects_finding=dict(CORR), depends_on=[""]), False),
    ("lowercase rule dailies still declares, dependency refuses",
     job(corrects_finding={"rule": "dailies",
                           "waiting_on_job": "LOCK-U3"},
         depends_on=["LOCK-U3"]), False),
    ("declaration on a film job governs it too",
     job(kind="video", corrects_finding=dict(CORR),
         depends_on=["LOCK-U3"]), False),
]
for name, new, want in CASES:
    ok, msg = attempt(new)
    chk(name, ok == want and (want or "corrective" in msg), msg)

# waiting_on spelling variant on the lock itself: uppercase HADI is
# truthy, so the gate still treats the target as waiting.
base2 = copy.deepcopy(BASE)
base2[0]["waiting_on"] = "HADI"
ok, msg = attempt(job(corrects_finding=dict(CORR),
                      depends_on=["LOCK-U3"]), base=base2)
chk("waiting_on=HADI uppercase still waiting, dependency refuses",
    not ok and "corrective" in msg, msg)

# Transition probe (function level): grandfathered offender moving
# scheduled -> code-done, and declaration deletion with the job.
off = job(id="OFF-1", corrects_finding=dict(CORR),
          depends_on=["LOCK-U3"])
before = BASE + [copy.deepcopy(off)]
after = BASE + [dict(copy.deepcopy(off), status="code-done")]
probs = jobsdb.corrective_wait_problems(before, {"jobs": after})
print("grandfathered scheduled->code-done problems:", probs)
after2 = copy.deepcopy(BASE)
probs2 = jobsdb.corrective_wait_problems(before, {"jobs": after2})
print("corrective job deleted outright problems:", probs2)

print(f"PLANTS PASS {len(CASES) + 1 - len(fails)} FAIL {len(fails)}")
sys.exit(1 if fails else 0)
