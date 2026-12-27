#!/usr/bin/env python3
"""SYS-WRANGLER-REPEAT-WAKE probe: poll sequence idle -> live -> idle on the
same finished chunk/manifest must wake draft_finished ONCE (live: u3/c02
woke 03:16 and again 03:26 EST Dec 26, Blender ran the U4 dump between).
A new manifest (redraw, different bytes) must wake again.
Run from OPS: python3 ~/workspace/projects/section-zero-blender/work/sys-wrangler-repeat-wake/probe.py
"""
import json, os, sys, tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
sys.path.insert(0, os.path.join(OPS, "roles"))
import render_wrangler as RW  # noqa: E402

NOW = 1798270560.0
fails = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f" :: {detail}"))
    if not cond:
        fails.append(name)


def chunk(root, blend_sha="a" * 64):
    d = os.path.join(root, "u3", "c02")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "manifest.json")
    json.dump({"unit": "u3", "chunk": "c02", "start": 843, "end": 1302,
               "percent": 40, "step": 3, "samples": 1,
               "blend": "/x/Picture-03-GEN-c02.blend",
               "blend_sha256": blend_sha, "inputs": []}, open(p, "w"))
    os.utime(p, (NOW - 600, NOW - 600))
    for f in RW._draft_grid(843, 1302, 3):
        fp = os.path.join(d, f"f_{f:04d}.png")
        open(fp, "wb").write(b"\x89PNG" + b"x" * 2000)
        os.utime(fp, (NOW - 180, NOW - 180))
    rec = {n: {"verdict": "PASS"} for n in RW.REQUIRED_DRAFT_CHECKS}
    json.dump({"unit": "u3", "chunk": "c02", "checks": rec},
              open(os.path.join(d, "film-checks.json"), "w"))


RP = {"done": 1374, "total": 2748, "unit": "U2", "job": "RENDER-U2",
      "blend": "unit2-build/Picture-02-GEN.blend", "s_per_frame": 7.3,
      "last_frame_t": NOW - 40000}
REG = {"focus": {"allowed_units": ["U3"]},
       "deliverables": {"locked_units": ["U1", "U2"]}, "jobs": [
    {"id": "RENDER-U2", "unit": "U2", "status": "held", "type": "build",
     "render_kind": "final", "final_queue": True,
     "hold": "finals queued until all video work done"}]}


def poll(root, live, state):
    """One wrangler poll as main() runs it: new = active - prev active."""
    active, upd = RW.evaluate(NOW, live, RP, REG, {"items": []}, state,
                              {"cmdlines": [], "draft": RW.draft_activity(root)})
    new = sorted(set(active) - set(state.get("active", [])))
    return new, active, dict(state, active=sorted(active), **upd)


with tempfile.TemporaryDirectory() as root:
    chunk(root)
    state = {}
    wakes = []
    for live in (False, True, False, False):   # 03:16 idle, U4 dump, 03:26 idle
        new, active, state = poll(root, live, state)
        wakes += [k for k in new if k.startswith("draft_finished")]
    check("same chunk/manifest idle->live->idle wakes once",
          len(wakes) == 1, f"wakes={wakes}")
    # redraw: new manifest bytes, same chunk -> wakes again
    chunk(root, blend_sha="b" * 64)
    new, active, state = poll(root, False, state)
    check("new manifest wakes again",
          any(k.startswith("draft_finished") for k in new), f"new={new}")
    new, active, state = poll(root, True, state)
    new, active, state = poll(root, False, state)
    check("redrawn manifest also wakes only once",
          not any(k.startswith("draft_finished") for k in new), f"new={new}")

print("FAILURES", fails if fails else "none")
sys.exit(1 if fails else 0)
