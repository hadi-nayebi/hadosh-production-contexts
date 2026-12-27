#!/usr/bin/env python3
"""Known-bad first (SYS-CODEDONE-REVIEW-ENTRY): on the pre-fix jobsdb,
a build/research job entering code-done with NO scheduled/running review
naming it is accepted. Temp registers only; live jobs.json untouched.
Run from OPS: python3 ../../../../projects/section-zero-blender/work/sys-codedone-review-entry/before.py
"""
import copy, json, os, sys, tempfile
sys.path.insert(0, os.getcwd())
import jobsdb

CP = dict(scope="single",
          boundary="in scope: probe job; out of scope: everything else",
          reference="live code-done shapes Dec 25 21:39",
          known_bad="code-done with no review naming it accepted",
          live_shape="live jobs.json code-done x reviews shapes")


def job(**kw):
    j = dict(id="PROBE-1", type="build", status="running", worker="probe",
             kind="system", started_at="2026-12-26T03:00:00-05:00",
             est_min=5, claim_proof=copy.deepcopy(CP),
             code_done=dict(derived=[], derived_none="probe",
                            hostile=[], hostile_na="probe"),
             hold="probe hold")
    j.update(kw)
    return j


def attempt(prev_jobs, mutate):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": prev_jobs}).encode())
    os.close(fd)
    try:
        jobsdb.update(lambda d: mutate(d) and None, path=path)
        return True, ""
    except ValueError as e:
        return False, str(e)
    finally:
        os.unlink(path)


cases = [
    ("build -> code-done, no review at all",
     [job()], lambda d: d["jobs"][0].update(status="code-done")),
    ("research -> code-done, no review at all",
     [job(type="research")],
     lambda d: d["jobs"][0].update(status="code-done")),
    ("build -> code-done, review names a different job",
     [job(), job(id="REV-OTHER", type="review", status="scheduled",
                 reviews=["OTHER-1"])],
     lambda d: d["jobs"][0].update(status="code-done")),
    ("build -> code-done, reviews is a string naming it",
     [job(), job(id="REV-PROBE-1", type="review", status="scheduled",
                 reviews="PROBE-1")],
     lambda d: d["jobs"][0].update(status="code-done")),
    ("build -> code-done, malformed reviews entry beside it",
     [job(), job(id="REV-PROBE-1", type="review", status="scheduled",
                 reviews=["PROBE-1", 42])],
     lambda d: d["jobs"][0].update(status="code-done")),
    ("REFERENCE build -> code-done, same-batch scheduled review lists it",
     [job()],
     lambda d: (d["jobs"][0].update(status="code-done"),
                d["jobs"].append(job(id="REV-PROBE-1", type="review",
                                     status="scheduled",
                                     reviews=["PROBE-1"])))),
    ("REFERENCE review job -> code-done, no own review",
     [job(id="REV-X", type="review")],
     lambda d: d["jobs"][0].update(status="code-done")),
    ("REFERENCE ops job -> code-done, no own review",
     [job(id="OPS-X", type="ops")],
     lambda d: d["jobs"][0].update(status="code-done")),
]
for name, prev, mutate in cases:
    ok, msg = attempt(copy.deepcopy(prev), mutate)
    print(f"{'ACCEPTED' if ok else 'REFUSED '} {name}"
          + ("" if ok else f"  [{msg[:160]}]"))
print("check naming for uncovered code-done:",
      getattr(jobsdb, "code_done_review_issues", None))
