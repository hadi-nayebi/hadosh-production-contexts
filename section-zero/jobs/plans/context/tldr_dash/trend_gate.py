#!/usr/bin/env python3
"""trend_gate.py — gate for trend_dash.py (flag dash-flag-20261212-2044-1 + FOCUS-REWORK 2026-12-13).
Run after EVERY edit to trend_dash.py:  python3 trend_gate.py [path]
1. Exit 1 (refuse) if the module does not compile — a SyntaxError in this shared
   module blanked dashboard TRENDS at 20:38 (L-368).
2. Exit 1 if any focus area in plans/hq/FOCUS.md has no chart panel
   (trend_dash.py --check-focus), so the chart can never lag the current focus
   (Hadi 2026-12-13 19:59).
3. Exit 1 if the JOB SYSTEM composition section cannot be drawn (CHART-JOBFLOW-2255, Hadi 22:55):
   jobflow_chart.py + jobflow.py must compile and hidden_files/tldr/jobflow.json must be fresh
   (<=30 min) with every series (trend_dash.py --check-jobflow). Run tldr/dash/jobflow.py first.
4. Exit 1 if the last built chart (chart_gate.json) did not carry the section (jobflow_section false)."""
import py_compile, sys, os, subprocess
_args = [a for a in sys.argv[1:] if not a.startswith("--")]
target = _args[0] if _args else os.path.join(os.path.dirname(os.path.abspath(__file__)), "trend_dash.py")
try:
    py_compile.compile(target, doraise=True)
except py_compile.PyCompileError as e:
    print(f"REFUSED: {target} does not compile: {e}"); sys.exit(1)
print(f"ok: {target} compiles")
r = subprocess.run([sys.executable, target, "--check-focus"], capture_output=True, text=True, timeout=60)
print((r.stdout or r.stderr).strip())
if r.returncode:
    sys.exit(r.returncode)
d = os.path.dirname(os.path.abspath(target))
for m in ("jobflow.py", "jobflow_chart.py"):
    try:
        py_compile.compile(os.path.join(d, m), doraise=True)
    except Exception as e:
        print(f"REFUSED: {m} missing or does not compile: {e}"); sys.exit(1)
r = subprocess.run([sys.executable, target, "--check-jobflow"], capture_output=True, text=True, timeout=60)
print((r.stdout or r.stderr).strip())
if r.returncode:
    sys.exit(r.returncode)
if "--built" in sys.argv:  # after a build: the posted PNG must carry the section
    import json
    gs = json.load(open(os.path.expanduser("~/workspace/goals/section-zero-polish-through-language-space/hidden_files/tldr/chart_gate.json")))
    if not gs.get("jobflow_section"):
        print("REFUSED: last built chart has no JOB SYSTEM section (chart_gate.json jobflow_section)"); sys.exit(1)
    print("ok: last build carries the JOB SYSTEM section")
