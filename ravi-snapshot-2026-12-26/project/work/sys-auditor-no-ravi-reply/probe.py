#!/usr/bin/env python3
"""SYS-AUDITOR-NO-RAVI-REPLY probe: old prompt/report fail, new pass."""
import os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
W = os.path.dirname(os.path.abspath(__file__))

def prompt_ok(p):
    return ('Never write a "RAVI →" reply' in p and "replies under it" not in p
            and "End your report after the Verified line" in p)

def report_ok(r):
    return "RAVI →" not in r

old_prompt = ('REPORTS VISIBLE: every report starts with exactly "AUDITOR:" and Ravi posts it '
              'for Hadi and replies under it with "RAVI → AUDITOR:".')
new_prompt = open(os.path.join(W, "prompt.txt")).read()
hooks = open(os.path.join(OPS, "roles/HOOKS.md")).read()
ap = hooks.split("### section-zero-standards-auditor", 1)[1].split("Dry-run proof", 1)[0]
bad_report = ("AUDITOR: 1 findings (1 new, 0 recurring) · 20 of 21 rules clean\n"
              "MIX: 2 video jobs running\nDO NOW: Ravi launch the ready video jobs.\n"
              "RAVI → AUDITOR:\nVERIFIED: True alarm.\nMain agent: post the report and launch U4-DUMP.")
good_report = ("AUDITOR: 1 findings (1 new, 0 recurring) · 20 of 21 rules clean\n"
               "MIX: 2 video jobs running\nDO NOW: Ravi launch the ready video jobs. Done when 3 video jobs run.\n"
               "Verified: drift.json confirms 20/21 rules clean.")
cases = [
    ("old prompt refused", not prompt_ok(old_prompt)),
    ("new prompt passes", prompt_ok(new_prompt)),
    ("HOOKS.md copy passes", prompt_ok(ap)),
    ("HOOKS.md copy carries live prompt verbatim", new_prompt.strip() in ap),
    ("report with pre-written RAVI reply refused", not report_ok(bad_report)),
    ("report without RAVI reply passes", report_ok(good_report)),
]
for name, ok in cases:
    print(("PASS " if ok else "FAIL ") + name)
print(f"{sum(ok for _, ok in cases)}/{len(cases)} PASS")
sys.exit(0 if all(ok for _, ok in cases) else 1)
