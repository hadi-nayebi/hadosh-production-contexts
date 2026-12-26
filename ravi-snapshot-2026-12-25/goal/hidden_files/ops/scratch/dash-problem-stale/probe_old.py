"""Known-bad probe: the pre-fix dashboard.py (dashboard-before.py, copied
before the edit) fails every DASH-PROBLEM-STALE guard."""
import os
here = os.path.dirname(os.path.abspath(__file__))
old = open(os.path.join(here, "dashboard-before.py")).read()
checks = [
    ("old: two drift.json read sites (diag + strip)",
     old.count('os.path.join(OPS, "drift.json")') == 2),
    ("old: 25 min window accepts a full auditor interval (20 min) as fresh",
     "25 * 60" in old and 20 * 60 < 25 * 60),
    ("old: writes the result back, refreshing mtime",
     "json.dump(_dr" in old and 'open(_dp, "w")' in old),
    ("old: no single load_drift snapshot",
     "def load_drift" not in old),
]
for name, cond in checks:
    print(("PASS " if cond else "FAIL ") + name)
print(f"\n{sum(c for _, c in checks)}/{len(checks)} known-bad traits present in pre-fix code")
raise SystemExit(0 if all(c for _, c in checks) else 1)
