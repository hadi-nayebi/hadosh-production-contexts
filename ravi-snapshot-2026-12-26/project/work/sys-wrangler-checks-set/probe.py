#!/usr/bin/env python3
"""SYS-WRANGLER-CHECKS-SET probe: partial film-checks set must not read
checks_pass / wake draft_finished. Hermetic temp draft trees.
Usage: from OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-wrangler-checks-set/probe.py`"""
import json, os, sys, tempfile
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS); sys.path.insert(0, os.path.join(OPS, "roles"))
import render_wrangler as RW
NOW = 1798270560.0
fails = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f" :: {detail}"))
    if not cond: fails.append(name)

def tree(checks):
    root = tempfile.mkdtemp()
    d = os.path.join(root, "u3", "c03"); os.makedirs(d)
    json.dump({"unit": "u3", "chunk": "c03", "start": 1303, "end": 2188,
               "percent": 40, "step": 3, "samples": 1},
              open(os.path.join(d, "manifest.json"), "w"))
    for f in RW._draft_grid(1303, 2188, 3):
        open(os.path.join(d, f"f_{f:04d}.png"), "wb").write(b"\x89PNG" + b"x" * 2000)
    if checks is not None:
        json.dump({"unit": "u3", "chunk": "c03", "checks": checks},
                  open(os.path.join(d, "film-checks.json"), "w"))
    return root

def conds(root):
    draft = RW.draft_activity(root)
    active, summary = RW._draft_conditions(NOW, False, draft)
    return draft, active, summary

P = {"verdict": "PASS"}
# reference: full live set
draft, a, s = conds(tree({"draft-frames": P, "every-frame-compare": P, "unit-gate": P}))
check("full set PASS: checks_pass, draft_finished",
      draft["checks_pass"] and any(k.startswith("draft_finished") for k in a), str((draft.get("checks_pass"), sorted(a))))
# known-bad: only draft-frames
draft, a, s = conds(tree({"draft-frames": P}))
check("only draft-frames PASS: not checks_pass, no draft_finished",
      not draft["checks_pass"] and not any(k.startswith("draft_finished") for k in a), str((draft.get("checks_pass"), sorted(a))))
check("only draft-frames PASS: checks_failed names missing compare+gate",
      any(k.startswith("draft_checks_failed") and "every-frame-compare" in v and "unit-gate" in v
          for k, v in a.items()), str(a))
# each single omission
for omit in ("draft-frames", "every-frame-compare", "unit-gate"):
    full = {"draft-frames": P, "every-frame-compare": P, "unit-gate": P}
    del full[omit]
    draft, a, s = conds(tree(full))
    check(f"missing {omit}: checks_failed naming it, never finished",
          not draft["checks_pass"]
          and any(k.startswith("draft_checks_failed") and omit in v for k, v in a.items())
          and not any(k.startswith("draft_finished") for k in a), str(a))
# suffixed compare alone does not satisfy the required name
draft, a, s = conds(tree({"draft-frames": P, "every-frame-compare-c03": P, "unit-gate": P}))
check("suffixed compare only: missing every-frame-compare named",
      not draft["checks_pass"] and any("every-frame-compare" in v for v in a.values()), str(a))
# extra check FAIL still refuses; extra PASS beside full set passes (live c02 shape)
draft, a, s = conds(tree({"draft-frames": P, "every-frame-compare": P, "unit-gate": P,
                          "every-frame-compare-c03": P}))
check("full set + extra PASS (live c02 shape): finished", draft["checks_pass"], str(draft.get("checks")))
draft, a, s = conds(tree({"draft-frames": P, "every-frame-compare": P, "unit-gate": P,
                          "screen-floors": {"verdict": "FAIL"}}))
check("full set + extra FAIL: not checks_pass, named",
      not draft["checks_pass"] and any("screen-floors" in v for v in a.values()), str(a))
# hostile shapes
for name, checks in [
    ("empty checks dict", {}),
    ("verdict list", {"draft-frames": {"verdict": ["PASS"]}, "every-frame-compare": P, "unit-gate": P}),
    ("verdict bool", {"draft-frames": {"verdict": True}, "every-frame-compare": P, "unit-gate": P}),
    ("check entry not dict", {"draft-frames": "PASS", "every-frame-compare": P, "unit-gate": P}),
    ("checks not dict", ["draft-frames"]),
]:
    draft, a, s = conds(tree(checks))
    check(f"hostile {name}: not checks_pass, no crash, never finished",
          not draft["checks_pass"] and not any(k.startswith("draft_finished") for k in a), str(a))
draft, a, s = conds(tree(None))
check("no film-checks.json: not checks_pass, checks_failed",
      not draft["checks_pass"] and any(k.startswith("draft_checks_failed") for k in a), str(a))
print("FAILURES", fails if fails else "none")
sys.exit(1 if fails else 0)
