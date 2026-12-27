#!/usr/bin/env python3
"""Reviewer plants for SYS-WRANGLER-CHECKS-SET: mutant + hostile shapes.
Temp trees only; live files untouched."""
import importlib.util, json, os, shutil, sys, tempfile, time

OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, os.path.join(OPS, "roles"))
import render_wrangler as RW

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (" " + extra if extra else ""))
    if not cond: fails.append(name)

def tree(checks):
    root = tempfile.mkdtemp(prefix="rev-wrangler-")
    d = os.path.join(root, "u3", "c01"); os.makedirs(d)
    json.dump({"unit": "u3", "chunk": "c01", "start": 1, "end": 7, "step": 3},
              open(os.path.join(d, "manifest.json"), "w"))
    for f in (1, 4, 7):
        open(os.path.join(d, f"f_{f:04d}.png"), "wb").write(b"x" * 2000)
    if checks is not None:
        json.dump({"checks": checks}, open(os.path.join(d, "film-checks.json"), "w"))
    return root

P = {"verdict": "PASS"}; F = {"verdict": "FAIL"}
FULL = {"draft-frames": P, "every-frame-compare": P, "unit-gate": P}

def activity(checks, mod=RW):
    root = tree(checks)
    try: return mod.draft_activity(root)
    finally: shutil.rmtree(root)

# 1. full set passes; each omission refuses by name
a = activity(FULL); check("full set checks_pass", a["checks_pass"] is True and a["checks_missing"] == [])
for omit in FULL:
    sub = {k: v for k, v in FULL.items() if k != omit}
    a = activity(sub)
    check(f"omit {omit} refused", a["checks_pass"] is False and a["checks_missing"] == [omit])

# 2. film_gate-only set (no unit-gate): the named-limit false wake, by name
a = activity({"draft-frames": P, "every-frame-compare": P})
check("film_gate-only set wakes missing unit-gate (named limit)",
      a["checks_pass"] is False and a["checks_missing"] == ["unit-gate"])

# 3. hostile verdict shapes: no crash, never pass
for name, checks in [
    ("verdict lowercase pass", {**FULL, "unit-gate": {"verdict": "pass"}}),
    ("verdict PASS with space", {**FULL, "unit-gate": {"verdict": " PASS"}}),
    ("verdict list", {**FULL, "unit-gate": {"verdict": ["PASS"]}}),
    ("verdict unhashable dict", {**FULL, "unit-gate": {"verdict": {"x": 1}}}),
    ("entry string PASS", {**FULL, "unit-gate": "PASS"}),
    ("extra check FAIL", {**FULL, "screen-floors": F}),
    ("extra check garbage", {**FULL, "screen-floors": {"verdict": None}}),
    ("checks list", ["draft-frames"]),
    ("checks string", "PASS"),
]:
    try:
        a = activity(checks); ok = a["checks_pass"] is False
    except Exception as e:
        ok = False; print("  crash:", e)
    check("hostile: " + name, ok)

# 4. mutant: drop unit-gate from REQUIRED -> omission case must flip (tests bite)
spec = importlib.util.spec_from_file_location(
    "rw_mut", os.path.join(OPS, "roles", "render_wrangler.py"))
src = open(os.path.join(OPS, "roles", "render_wrangler.py")).read()
mut_src = src.replace('REQUIRED_DRAFT_CHECKS = ("draft-frames", "every-frame-compare", "unit-gate")',
                      'REQUIRED_DRAFT_CHECKS = ("draft-frames", "every-frame-compare")')
assert mut_src != src
tmp = tempfile.mkdtemp(); mp = os.path.join(tmp, "rw_mut.py")
open(mp, "w").write(mut_src)
spec = importlib.util.spec_from_file_location("rw_mut", mp)
mut = importlib.util.module_from_spec(spec); spec.loader.exec_module(mut)
a = activity({"draft-frames": P, "every-frame-compare": P}, mod=mut)
check("mutant without unit-gate passes partial set (probe bites)", a["checks_pass"] is True)
shutil.rmtree(tmp)

# 5. live read: newest chunk judged, no false finished
live = RW.draft_activity()
print("live:", {k: live.get(k) for k in ("state", "unit", "chunk", "checks_pass", "checks_missing")})
check("live checks_pass consistent with missing", live["checks_pass"] == (not live["checks_missing"]
      and all(v == "PASS" for v in live["checks"].values())))

print("FAILURES", fails or "none")
sys.exit(1 if fails else 0)
