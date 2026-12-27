#!/usr/bin/env python3
"""Known-bad probe (SYS-ARCHIVE-GAP-DEC26D): a video research AUDIT
job entering code-done through the real jobsdb write edge with a
printed dimension neither judged nor named-unjudged must refuse by
name. Before the fix it is accepted (the hole: archive gap
'audit judge: printed dimension never judged' x25). Temp register
only; the live register is never touched.
Run from OPS: python3 ../../projects/section-zero-blender/work/sys-archive-gap-dec26d/probe.py
"""
import copy, json, os, sys, tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

BASE = {"requests": [], "jobs": [
    {"id": "U9-PROBE-AUDIT", "kind": "video", "type": "research",
     "unit": ["U9"], "status": "running", "est_min": 8,
     "started_at": "2026-12-26T13:00:00-05:00",
     "worker": "probe",
     "skills": ["~/workspace/custom-skills/worker_research/SKILL.md"],
     "prose_count_evidence": {"claim": "none",
                              "reason": "probe: no evidence prose"},
     "census_evidence": {"claim": "none",
                         "reason": "probe: no census claimed"},
     "film_use": {"consumer": "U9-GEN-BUILD-1",
                  "element": "probe element the GEN build declares"}},
    {"id": "U9-GEN-BUILD-1", "kind": "video", "type": "build",
     "unit": ["U9"], "status": "scheduled", "est_min": 20,
     "skills": ["~/workspace/custom-skills/worker_build/SKILL.md"]},
    {"id": "REV-U9-PROBE-AUDIT", "kind": "video", "type": "review",
     "unit": ["U9"], "status": "scheduled", "est_min": 6,
     "reviews": ["U9-PROBE-AUDIT"],
     "skills": ["~/workspace/custom-skills/worker_review/SKILL.md"]},
]}

CASES = [
    ("no judged_dimensions record at all", None, False),
    ("printed dimension neither judged nor named",
     {"printed": ["alpha", "users"], "judged": ["alpha"],
      "unjudged": []}, False),
    ("empty judged list",
     {"printed": ["alpha"], "judged": [], "unjudged": [
         {"dimension": "alpha", "reason": "not measured here",
          "consumer": "U4-GEN-INPUTS"}]}, False),
    ("all printed judged", {"printed": ["alpha", "users"],
     "judged": ["alpha", "users"], "unjudged": []}, True),
    ("unjudged named with reason and consumer",
     {"printed": ["alpha", "users"], "judged": ["alpha"],
      "unjudged": [{"dimension": "users",
                    "reason": "presence unrecorded in dump",
                    "consumer": "U4-GEN-INPUTS"}]}, True),
]

fails = []
for label, rec, want_accept in CASES:
    td = tempfile.mkdtemp(prefix="jd-probe-")
    path = os.path.join(td, "jobs.json")
    with open(path, "w") as f:
        json.dump(copy.deepcopy(BASE), f)

    def enter(d, rec=rec):
        for j in d["jobs"]:
            if j["id"] == "U9-PROBE-AUDIT":
                j["status"] = "code-done"
                if rec is not None:
                    j["judged_dimensions"] = copy.deepcopy(rec)
    try:
        jobsdb.update(enter, path=path)
        got, why = True, "accepted"
    except Exception as e:  # refusal by name at the write edge
        got, why = False, str(e)[:160]
    ok = got == want_accept
    print(f"{'PASS' if ok else 'FAIL'} {label}: "
          f"{'accepted' if got else 'refused'} ({why})")
    if not ok:
        fails.append(label)
print("PROBE", "PASS" if not fails else f"FAIL {fails}")
sys.exit(1 if fails else 0)
