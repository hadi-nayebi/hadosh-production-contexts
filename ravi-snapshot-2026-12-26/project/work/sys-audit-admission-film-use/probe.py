#!/usr/bin/env python3
"""Known-bad / reference probe for SYS-AUDIT-ADMISSION-FILM-USE.

Plants temp registers through the real jobsdb.update write edge:
an audit with no film_use entering running/code-done (must refuse
after the fix, writes clean before it), an audit with a valid
film_use (must pass), a non-audit research job without film_use
(must pass), a system audit without film_use (must pass).
Run from OPS: python3 ../../projects/section-zero-blender/work/sys-audit-admission-film-use/probe.py
"""
import copy
import json
import os
import sys
import tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb  # noqa: E402

CP = dict(scope="single",
          boundary="in scope: probe job; out of scope: everything else",
          reference="probe reference that must pass",
          known_bad="probe known bad that must fail",
          live_shape="live register shape Dec 26")
START = "2026-12-26T13:00:00-05:00"
FILM_USE = {"consumer": "U4-GEN-INPUTS",
            "element": "Unit 4 GEN spec fill for the workspace fields"}


def consumer():
    return dict(id="U4-GEN-INPUTS", kind="video", type="research",
                status="scheduled", est_min=15, depends_on=[],
                claim_proof=copy.deepcopy(CP))


def audit(**kw):
    j = dict(id="U4-PROBE-AUDIT", kind="video", type="research",
             status="scheduled", est_min=8, worker="probe",
             started_at=START, claim_proof=copy.deepcopy(CP),
             prose_count_evidence={"claim": "none",
                                   "reason": "probe: no evidence prose"},
             census_evidence={"claim": "none",
                              "reason": "probe: no census claimed"},
             judged_dimensions={"printed": ["probe_dim"],
                                "judged": ["probe_dim"],
                                "unjudged": []})
    j.update(kw)
    return j


def review():
    return dict(id="REV-U4-PROBE-AUDIT", kind="video", type="review",
                status="scheduled", est_min=6, depends_on=[],
                reviews=["U4-PROBE-AUDIT"],
                claim_proof=copy.deepcopy(CP))


def attempt(jobs, mutate):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": jobs}).encode())
    os.close(fd)
    try:
        jobsdb.update(lambda d: mutate(d) and None, path=path)
        return True, ""
    except ValueError as e:
        return False, str(e)
    finally:
        os.unlink(path)


def enter(target, **kw):
    jobs = [consumer(), audit(**kw), review()]
    return attempt(jobs, lambda d: d["jobs"][1].update(status=target))


CASES = [
    ("audit no film_use -> running", enter("running"), False),
    ("audit no film_use -> code-done", enter("code-done"), False),
    ("audit valid film_use -> running",
     enter("running", film_use=copy.deepcopy(FILM_USE)), True),
    ("audit valid film_use -> code-done",
     enter("code-done", film_use=copy.deepcopy(FILM_USE)), True),
    ("non-audit research no film_use -> running",
     attempt([consumer(), audit(id="U4-PROBE-RESEARCH")],
             lambda d: d["jobs"][1].update(status="running")), True),
    ("system audit no film_use -> running",
     attempt([consumer(), audit(id="SYS-PROBE-AUDIT", kind="system")],
             lambda d: d["jobs"][1].update(status="running")), True),
    ("audit no film_use stays scheduled (registration open)",
     attempt([consumer()],
             lambda d: d["jobs"].append(audit())), True),
]

fails = 0
for name, (ok, msg), want in CASES:
    good = ok == want
    fails += 0 if good else 1
    print(("PASS " if good else "FAIL ") + name
          + f" accepted={ok} want={want}"
          + ("" if good else f" msg={msg[:200]}"))
print(f"PROBE {'PASS' if fails == 0 else 'FAIL'} cases={len(CASES)} "
      f"fails={fails}")
sys.exit(1 if fails else 0)
