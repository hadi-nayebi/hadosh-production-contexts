#!/usr/bin/env python3
"""SYS-WRANGLER-NO-RAVI-REPLY probe: old prompt/report fail, new pass."""
import os, re, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
W = os.path.dirname(os.path.abspath(__file__))

def prompt_ok(p):
    return ('Never write a "RAVI →" reply' in p and "replies under it" not in p
            and "End your report after the Verified line" in p)

def report_ok(r):
    return "RAVI →" not in r

old_prompt = ('REPORTS VISIBLE: every report starts with exactly "WRANGLER:" and Ravi posts it '
              'for Hadi and replies under it with "RAVI → WRANGLER:" in five parts '
              '(Verified, Cause, Action, Watcher health, Trend).')
new_prompt = open(os.path.join(W, "prompt.txt")).read()
hooks = open(os.path.join(OPS, "roles/HOOKS.md")).read()
wp = hooks.split("### section-zero-render-wrangler", 1)[1].split("### section-zero-standards-auditor", 1)[0]
bad_report = "WRANGLER: routine check · nothing found\nORDERS: none\nRAVI → WRANGLER:\nVerified: true"
good_report = "WRANGLER: routine check · nothing found\nORDERS: none — no action required.\nVerified: ps agrees"
cases = [
    ("old prompt refused", not prompt_ok(old_prompt)),
    ("new prompt passes", prompt_ok(new_prompt)),
    ("HOOKS.md copy passes", prompt_ok(wp)),
    ("HOOKS.md copy carries live prompt verbatim", new_prompt.strip() in wp),
    ("report with pre-written RAVI reply refused", not report_ok(bad_report)),
    ("report without RAVI reply passes", report_ok(good_report)),
]
for name, ok in cases:
    print(("PASS " if ok else "FAIL ") + name)
print(f"{sum(ok for _, ok in cases)}/{len(cases)} PASS")
sys.exit(0 if all(ok for _, ok in cases) else 1)
