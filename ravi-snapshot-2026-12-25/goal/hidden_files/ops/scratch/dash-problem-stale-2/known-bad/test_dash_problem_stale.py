"""Tests for DASH-PROBLEM-STALE (dashboard order, Dec 25 2026 03:29).

The 03:29 dashboard's Problem panel showed the 03:09 auditor drift
(slot idle, WIP 9) while the Drift strip showed the fresh result
(busy, WIP 7). Three causes, each pinned here:
(a) two reads of drift.json at different times (diagnosis in render(),
    strip in _render()) with the auditor writing in between;
(b) a 25 min freshness window longer than the auditor's 20 min
    interval, so a full-interval-old result counted as fresh;
(c) render() wrote the result back to drift.json, refreshing its
    mtime so stale content looked fresh on the next run.
Fix: load_drift() loads once per dashboard, the same object feeds
drift_diag() (Problem panel) and drift_check.strip_lines() (strip),
the auditor is the file's only writer, and its result is used only
while younger than half its interval. DASH-PROBLEM-STALE-2: age from\nthe content t (not mtime), wrong shape recomputes, atomic auditor write.\nPlain Python, seconds."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dashboard as d
import drift_check

ok = []
def check(name, cond):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name)

NOW = 1_800_000_000.0
STALE = {"t": NOW - 20 * 60, "rules": 16, "rules_clean": 14, "findings": [
    {"rule": "CONSTRAINT", "severity": "drift", "evidence": "Blender slot idle",
     "order": "DO NOW: Ravi admit the next Blender session. Done when blender runs."},
    {"rule": "WIP", "severity": "drift", "evidence": "9 started in-focus jobs > cap 6",
     "order": "DO NOW: Ravi launch nothing new. Done when WIP is at or under 6."}]}
FRESH = {"t": NOW, "rules": 16, "rules_clean": 15, "findings": [
    {"rule": "WIP", "severity": "drift", "evidence": "7 started in-focus jobs > cap 6",
     "order": "DO NOW: Ravi launch nothing new. Done when WIP is at or under 6."}]}

tmp = tempfile.mkdtemp(prefix="dash-problem-stale-")
path = os.path.join(tmp, "drift.json")

def write(res, age_s):
    with open(path, "w") as f:
        json.dump(res, f)
    os.utime(path, (NOW - age_s, NOW - age_s))

def recompute_fresh():
    return FRESH

# (b) the 03:09 case: a full auditor interval old is NOT fresh any more
write(STALE, 20 * 60)
res, src = d.load_drift(NOW, path=path, recompute=recompute_fresh)
check("20-min-old auditor result recomputed, not shown (03:09 known-bad)",
      src == "recomputed" and res is FRESH)
write(STALE, d.DRIFT_FRESH_S)   # boundary: exactly half the interval
res, src = d.load_drift(NOW, path=path, recompute=recompute_fresh)
check("result exactly DRIFT_FRESH_S old recomputed", src == "recomputed")
write(FRESH, 60)
res, src = d.load_drift(NOW, path=path, recompute=lambda: STALE)
check("young auditor result used as-is, no recompute",
      src == "auditor" and res["findings"][0]["evidence"].startswith("7 started"))
write(FRESH, -60)   # mtime in the future but content t = NOW: content decides
res, src = d.load_drift(NOW, path=path, recompute=recompute_fresh)
check("mtime ignored: fresh content with future mtime used", src == "auditor")

# DASH-PROBLEM-STALE-2 (REV-DASH-PROBLEM-STALE probe cases, known-bad on
# 1631e91): age comes from the result's own t, never the file's mtime,
# because drift.json is git-tracked (checkout/copy/touch refresh mtime).
OLD_T = dict(STALE, t=NOW - 3600)
write(OLD_T, 30)
res, src = d.load_drift(NOW, path=path, recompute=recompute_fresh)
check("probe 1: content t 1 h old, mtime 30 s -> recomputed", src == "recomputed" and res is FRESH)
write(dict(FRESH, t=NOW + 3600), 30)
res, src = d.load_drift(NOW, path=path, recompute=recompute_fresh)
check("probe 3: content t 1 h in the future -> recomputed", src == "recomputed")
write(dict(FRESH, t=NOW - d.DRIFT_FRESH_S), 30)
res, src = d.load_drift(NOW, path=path, recompute=recompute_fresh)
check("content t exactly DRIFT_FRESH_S old -> recomputed", src == "recomputed")
write(dict(FRESH, t=NOW - d.DRIFT_FRESH_S + 1), 3600)
res, src = d.load_drift(NOW, path=path, recompute=lambda: STALE)
check("content t 1 s inside bound, old mtime -> auditor", src == "auditor")
for bad in ({}, [], {"findings": "nope"}, {"findings": [{"rule": "WIP"}]},
            dict(FRESH, t="soon"), dict(FRESH, rules=True), {k: v for k, v in FRESH.items() if k != "t"},
            dict(FRESH, findings=[dict(FRESH["findings"][0], repeat="x2")])):
    write(bad, 30)
    res, src = d.load_drift(NOW, path=path, recompute=recompute_fresh)
    try:
        d.drift_diag(res); drift_check.strip_lines(res, max_lines=2); drew = True
    except Exception:
        drew = False
    check("probe 2: wrong shape " + json.dumps(bad)[:40] + " -> recomputed, panels draw",
          src == "recomputed" and res is FRESH and drew)
check("live auditor result shape accepted", d.drift_shape_ok(json.load(open(os.path.join(
      os.path.dirname(os.path.abspath(__file__)), "drift.json")))))

# atomic auditor write: tmp + os.replace, no truncate-in-place
apath = os.path.join(tmp, "atomic.json")
write(FRESH, 30); os.replace(path, apath)
ino = os.stat(apath).st_ino
drift_check.write_result(STALE, apath)
check("write_result replaces the file (new inode), content complete",
      os.stat(apath).st_ino != ino and json.load(open(apath)) == STALE)
check("write_result leaves no temp files", sorted(os.listdir(tmp)) == sorted(
      x for x in os.listdir(tmp) if not x.startswith(".drift.")))
here = os.path.dirname(os.path.abspath(__file__))
aud = open(os.path.join(here, "roles", "standards_auditor.py")).read()
dc = open(os.path.join(here, "drift_check.py")).read()
check("auditor and drift_check main write drift.json only via write_result",
      "drift_check.write_result(" in aud and 'open(os.path.join(OPS, "drift.json"), "w")' not in aud
      and 'open(os.path.join(HERE, "drift.json"), "w")' not in dc)
check("freshness window is half the auditor interval",
      d.DRIFT_FRESH_S * 2 == d.DRIFT_AUDITOR_INTERVAL_S == 20 * 60)

# missing / corrupt auditor output recomputes instead of failing the panel
res, src = d.load_drift(NOW, path=os.path.join(tmp, "absent.json"),
                        recompute=recompute_fresh)
check("missing auditor file recomputed", src == "recomputed" and res is FRESH)
with open(path, "w") as f:
    f.write("{not json")
os.utime(path, (NOW - 30, NOW - 30))
res, src = d.load_drift(NOW, path=path, recompute=recompute_fresh)
check("corrupt auditor file recomputed", src == "recomputed" and res is FRESH)

# (c) load_drift never writes the auditor's file (no mtime refresh)
write(STALE, 20 * 60)
before = (os.path.getmtime(path), open(path).read())
d.load_drift(NOW, path=path, recompute=recompute_fresh)
check("stale path leaves auditor file untouched",
      (os.path.getmtime(path), open(path).read()) == before)
write(FRESH, 60)
before = (os.path.getmtime(path), open(path).read())
d.load_drift(NOW, path=path, recompute=recompute_fresh)
check("fresh path leaves auditor file untouched",
      (os.path.getmtime(path), open(path).read()) == before)

# (a) one loaded object: Problem panel and strip agree, and an auditor
# write landing after the load cannot split them (the 03:29 race)
write(FRESH, 60)
res, src = d.load_drift(NOW, path=path, recompute=recompute_fresh)
write(STALE, 0)   # auditor writes a different result mid-draw
diag = d.drift_diag(res)
strip = drift_check.strip_lines(res, max_lines=2)
check("Problem panel and strip show the same finding",
      any("7 started" in x["problem"] for x in diag)
      and any("7 started" in line for line in strip))
check("neither panel shows the mid-draw write",
      not any("9 started" in x["problem"] for x in diag)
      and not any("9 started" in line for line in strip))
check("strip head counts the same findings as the panel",
      strip[0].startswith(f"Standards drift: {len(diag)} finding"))

# source guards: one read site, no write-back (the old code had both faults)
src_text = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "dashboard.py")).read()
check("exactly one drift.json path in dashboard.py (in load_drift)",
      src_text.count('os.path.join(OPS, "drift.json")') == 1)
check("no write-back of the drift result",
      "json.dump(_dr" not in src_text and 'open(_dp, "w")' not in src_text)

print(f"\n{sum(ok)}/{len(ok)} PASS")
sys.exit(0 if all(ok) else 1)
