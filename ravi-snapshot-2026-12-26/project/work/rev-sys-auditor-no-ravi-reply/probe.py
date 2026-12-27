#!/usr/bin/env python3
"""REV-SYS-AUDITOR-NO-RAVI-REPLY own plants: the prompt check must bite."""
import os
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")

def prompt_ok(p):  # same predicate as builder probe + test_roles check
    return ('Never write a "RAVI →" reply' in p and "replies under it" not in p
            and "End your report after the Verified line" in p)

live = open(os.path.join(PROJ, "work/sys-auditor-no-ravi-reply/prompt.txt")).read().strip()
hooks = open(os.path.join(OPS, "roles/HOOKS.md")).read()
ap = hooks.split("### section-zero-standards-auditor", 1)[1].split("Dry-run proof", 1)[0]

cases = [
    ("live prompt.txt passes", prompt_ok(live)),
    ("HOOKS.md auditor section passes", prompt_ok(ap)),
    ("prompt.txt verbatim inside HOOKS.md section", live in ap),
    ("plant: prohibition removed -> refused",
     not prompt_ok(live.replace('Never write a "RAVI →" reply', "Write the reply"))),
    ("plant: 'replies under it' re-added -> refused",
     not prompt_ok(live + ' Ravi posts it and replies under it with "RAVI → AUDITOR:".')),
    ("plant: end-line removed -> refused",
     not prompt_ok(live.replace("End your report after the Verified line.", ""))),
    ("plant: prohibition only in wrangler section does not save auditor section",
     not prompt_ok(ap.replace('Never write a "RAVI →" reply', "Never write a reply"))),
]
for name, ok in cases:
    print(("PASS " if ok else "FAIL ") + name)
print(f"{sum(ok for _, ok in cases)}/{len(cases)} PASS")
raise SystemExit(0 if all(ok for _, ok in cases) else 1)
