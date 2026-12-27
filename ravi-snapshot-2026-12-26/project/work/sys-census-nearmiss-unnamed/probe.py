#!/usr/bin/env python3
"""Known-bad probe: census near-miss unnamed (archive rows 203/210/211).

A keyword-bound census universe (grid audit: 139 classified + 24
near-miss named of 1356 drawn) entering code-done must refuse by
name; a full-universe census (judged + named-unjudged = source
count, counts printed in its log) must pass. Before the fix there
is no census gate, so every case below is accepted.
Run from PROJ: python3 work/sys-census-nearmiss-unnamed/probe.py
"""
import copy, json, os, sys, tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

TD = tempfile.mkdtemp(prefix="census-probe-")
LOG = os.path.join(TD, "run.log")
with open(LOG, "w") as f:
    f.write("drawn 1356 judged 139 named_unjudged 24 "
             "difference 1193\n"
             "materials 224 judged 66 named_unjudged 158 "
             "difference 0\n")

KEYWORD = {"censuses": [{
    "source": "unit4-build/dump every drawn object",
    "source_count": 1356, "judged_count": 139,
    "named_unjudged_count": 24,
    "unjudged_reasons": ["near-miss members named in evidence"],
    "command": "python3 work/u4-grid-arrow-world-audit/audit.py",
    "cwd": "PROJ", "log": LOG}]}
FULL = {"censuses": [{
    "source": "every material in the Unit 4 dump",
    "source_count": 224, "judged_count": 66,
    "named_unjudged_count": 158,
    "unjudged_reasons": ["other materials: no boat-named object "
                         "uses them"],
    "command": "python3 work/u4-boat-colour-audit/audit.py",
    "cwd": "PROJ", "log": LOG}]}
NONE = {"claim": "none",
        "reason": "no census universe claimed in this job"}


def problems(before_status, after_status, rec, jtype="research"):
    before = {"id": "PROBE-1", "type": jtype, "status": before_status}
    after = copy.deepcopy(before)
    after["status"] = after_status
    if rec is not None:
        after["census_evidence"] = copy.deepcopy(rec)
    fn = getattr(jobsdb, "census_problems", None)
    if fn is None:
        return []          # no gate: accepted (the bug)
    return fn([before], {"jobs": [after]})


CASES = [
    # (label, problems, expect_refused)
    ("keyword universe 139+24 of 1356 drawn",
     problems("running", "code-done", KEYWORD), True),
    ("absent record entering code-done",
     problems("running", "code-done", None), True),
    ("absent record entering done (skip)",
     problems("running", "done", None), True),
    ("full universe 66+158 of 224",
     problems("running", "code-done", FULL), False),
    ("claim none with reason",
     problems("running", "code-done", NONE), False),
]

# Live rows: the three archive findings' jobs entering code-done
# with no census record must refuse.
reg = json.load(open(os.path.join(OPS, "jobs.json")))
for jid in ("U4-CARD-CLEARANCE-AUDIT", "U4-GRID-ARROW-WORLD-AUDIT",
            "U4-NAMING-EMPHASIS-AUDIT-2"):
    live = [j for j in reg["jobs"] if j["id"] == jid][0]
    before = copy.deepcopy(live)
    before["status"] = "running"
    before.pop("census_evidence", None)
    after = copy.deepcopy(before)
    after["status"] = "code-done"
    fn = getattr(jobsdb, "census_problems", None)
    probs = fn([before], {"jobs": [after]}) if fn else []
    CASES.append((f"live {jid} no record", probs, True))

fails = 0
for label, probs, refused in CASES:
    ok = bool(probs) == refused
    fails += 0 if ok else 1
    print(f"{'PASS' if ok else 'FAIL'} {label}: "
          f"{'refused: ' + probs[0] if probs else 'accepted'}")
print(f"PROBE {'PASS' if fails == 0 else 'FAIL'} "
      f"{len(CASES) - fails} FAIL {fails}")
sys.exit(1 if fails else 0)
