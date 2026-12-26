"""Reviewer probe REV-DASH-PROBLEM-STALE: holes inside the claimed scope.
Claim (dashboard.py comment): auditor result used only while younger than
half its interval, 'no panel is more than 10 min behind'; missing or
unreadable auditor output recomputes."""
import json, os, sys, tempfile
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import dashboard as d

NOW = 1_800_000_000.0
tmp = tempfile.mkdtemp(prefix="rev-dash-stale-")
path = os.path.join(tmp, "drift.json")
FRESH = {"t": NOW, "rules": 16, "rules_clean": 15, "findings": []}

def write(obj, mtime):
    with open(path, "w") as f:
        json.dump(obj, f)
    os.utime(path, (mtime, mtime))

# 1. content an hour old, mtime fresh (git checkout / copy / touch of the
#    tracked drift.json): is the 10-min bound on the CONTENT enforced?
old = dict(FRESH, t=NOW - 3600, findings=[{"rule": "WIP", "severity": "drift",
        "evidence": "9 started", "order": "DO NOW: x. Done when y."}])
write(old, NOW - 30)
res, src = d.load_drift(NOW, path=path, recompute=lambda: FRESH)
print("1 content-age 3600s, mtime-age 30s ->", src,
      "| bound enforced:", src == "recomputed")

# 2. valid JSON, wrong shape, fresh mtime: unreadable as a drift result
for bad in ({}, [], {"findings": "nope"}, {"findings": [{"rule": "WIP"}]}):
    write(bad, NOW - 30)
    res, src = d.load_drift(NOW, path=path, recompute=lambda: FRESH)
    try:
        d.drift_diag(res); diag = "ok"
    except Exception as e:
        diag = f"raises {type(e).__name__}"
    print("2 shape", json.dumps(bad)[:40], "->", src, "| drift_diag:", diag)

# 3. content t in the future, mtime fresh
write(dict(FRESH, t=NOW + 3600), NOW - 30)
res, src = d.load_drift(NOW, path=path, recompute=lambda: FRESH)
print("3 content t +3600s future ->", src)
