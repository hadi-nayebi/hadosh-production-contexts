"""SYS-WRANGLER-DRAFT-TARGET probe: finished chunk draft + idle Blender slot
must be reported by the wrangler; parked final stays silent queued_for_final.
Run from OPS: python3 ~/workspace/projects/section-zero-blender/work/sys-wrangler-draft-target/probe.py
"""
import json, os, sys, tempfile, time

OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
sys.path.insert(0, os.path.join(OPS, "roles"))
import render_wrangler as RW  # noqa: E402

NOW = 1798270560.0  # 2026-12-26 02:36 EST
fails = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f" :: {detail}"))
    if not cond:
        fails.append(name)


def chunk(root, unit, cid, start, end, step=3, frames="all", checks="pass",
          manifest="ok", frame_age_s=180, manifest_age_s=600):
    d = os.path.join(root, unit, cid)
    os.makedirs(d, exist_ok=True)
    if manifest == "ok":
        m = {"unit": unit, "chunk": cid, "start": start, "end": end,
             "percent": 40, "step": step, "samples": 1,
             "blend": "/x/Picture-03-GEN-c03.blend", "blend_sha256": "a" * 64,
             "inputs": []}
        p = os.path.join(d, "manifest.json")
        json.dump(m, open(p, "w"))
        os.utime(p, (NOW - manifest_age_s, NOW - manifest_age_s))
    elif manifest == "garbage":
        open(os.path.join(d, "manifest.json"), "w").write("{not json")
    elif manifest == "wrongtype":
        json.dump({"unit": unit, "chunk": cid, "start": "1303", "end": end,
                   "step": True}, open(os.path.join(d, "manifest.json"), "w"))
    first = start + (-(start - 1)) % step
    grid = list(range(first, end + 1, step))
    if not grid or grid[0] != start:
        grid = [start] + grid
    todo = grid if frames == "all" else grid[:frames]
    for f in todo:
        p = os.path.join(d, f"f_{f:04d}.png")
        open(p, "wb").write(b"\x89PNG" + b"x" * 2000)
        os.utime(p, (NOW - frame_age_s, NOW - frame_age_s))
    if checks:
        verdict = "PASS" if checks == "pass" else "FAIL"
        json.dump({"unit": unit, "chunk": cid, "checks": {
            "draft-frames": {"verdict": verdict},
            "every-frame-compare": {"verdict": verdict}}},
            open(os.path.join(d, "film-checks.json"), "w"))
    return d


PARKED_RP = {"done": 1374, "total": 2748, "unit": "U2", "job": "RENDER-U2",
             "blend": "unit2-build/Picture-02-GEN.blend", "s_per_frame": 7.3,
             "last_frame_t": NOW - 40000}
PARKED_REG = {"focus": {"allowed_units": ["U3"]}, "jobs": [
    {"id": "RENDER-U2", "unit": "U2", "status": "held", "type": "build",
     "render_kind": "final", "final_queue": True,
     "hold": "finals queued until all video work done"}]}


def ev(root, live=False, reg=None, rp=None):
    draft = RW.draft_activity(root) if hasattr(RW, "draft_activity") else None
    return RW.evaluate(NOW, live, rp or PARKED_RP, reg or PARKED_REG,
                       {"items": []}, {},
                       {"cmdlines": [], "draft": draft})


with tempfile.TemporaryDirectory() as root:
    # known-bad live case: c03 finished 02:33, Blender idle, U2 parked
    chunk(root, "u3", "c03", 1303, 2188)
    a, upd = ev(root)
    check("finished draft + idle slot wakes by name",
          any(k.startswith("draft_finished:u3/c03") for k in a), str(sorted(a)))
    check("parked final itself stays silent (no dead/stalled/slow for U2)",
          not any(k.split(":")[0] in ("dead", "stalled", "slow", "contention")
                  for k in a), str(sorted(a)))
    check("draft summary reports c03 296/296 finished",
          upd.get("draft", {}).get("state") == "finished"
          and upd["draft"]["frames_done"] == 296
          and upd["draft"]["frames_expected"] == 296, str(upd.get("draft")))

with tempfile.TemporaryDirectory() as root:
    chunk(root, "u3", "c04", 2189, 2948, frames=40, checks=None, frame_age_s=60)
    a, upd = ev(root, live=True)
    check("draft drawing + Blender live: reported running, no wake",
          upd.get("draft", {}).get("state") == "running"
          and not any(k.startswith("draft_") for k in a), f"{sorted(a)} {upd.get('draft')}")

with tempfile.TemporaryDirectory() as root:
    chunk(root, "u3", "c04", 2189, 2948, frames=40, checks=None, frame_age_s=3600)
    a, upd = ev(root, live=False)
    check("half-drawn draft + idle slot + stale frames wakes",
          any(k.startswith("draft_unfinished_idle:u3/c04") for k in a), str(sorted(a)))

with tempfile.TemporaryDirectory() as root:
    chunk(root, "u3", "c03", 1303, 2188, checks="fail")
    a, upd = ev(root)
    check("complete frames but film checks FAIL: not 'finished', named",
          not any(k.startswith("draft_finished") for k in a)
          and any(k.startswith("draft_checks_failed:u3/c03") for k in a), str(sorted(a)))

with tempfile.TemporaryDirectory() as root:
    chunk(root, "u3", "c03", 1303, 2188, manifest="garbage")
    a, upd = ev(root)
    check("garbage manifest refuses by name, never silent",
          any(k.startswith("draft_unreadable:") for k in a), str(sorted(a)))

with tempfile.TemporaryDirectory() as root:
    chunk(root, "u3", "c03", 1303, 2188, manifest="wrongtype")
    a, upd = ev(root)
    check("wrong-type manifest fields refuse by name",
          any(k.startswith("draft_unreadable:") for k in a), str(sorted(a)))

with tempfile.TemporaryDirectory() as root:
    a, upd = ev(root)
    check("no draft tree: silent, draft state none",
          a == {} and upd.get("draft", {}).get("state") == "none",
          f"{sorted(a)} {upd.get('draft')}")

print("FAILURES", fails if fails else "none")
sys.exit(1 if fails else 0)
