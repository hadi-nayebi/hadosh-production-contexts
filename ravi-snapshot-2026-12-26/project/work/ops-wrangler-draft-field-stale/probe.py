#!/usr/bin/env python3
"""OPS-WRANGLER-DRAFT-FIELD-STALE probe.

Known-bad (live shape, Dec 26 2026): u3/c06 drafted and delivered, then
u3/c05's manifest was rewritten by a later re-prep/redraw, so the wrangler
payload named c05 as "the draft" on every poll. The latest chunk must be
derived from the draft folders by unit/chunk order, never from whichever
manifest was touched last; wake conditions stay on the latest-activity
chunk (an old chunk's known checks-FAIL must not alarm forever).

Run from PROJ: `python3 work/ops-wrangler-draft-field-stale/probe.py`
"""
import json, os, sys, tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
sys.path.insert(0, os.path.join(OPS, "roles"))
import render_wrangler as RW  # noqa: E402

NOW = 1798300000.0
fails = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name
          + ("" if cond else f" :: {detail}"))
    if not cond:
        fails.append(name)


def chunk(root, unit, cid, start, end, manifest_age_s, checks="pass",
          frames="all"):
    d = os.path.join(root, unit, cid)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "manifest.json")
    json.dump({"unit": unit, "chunk": cid, "start": start, "end": end,
               "percent": 40, "step": 3, "samples": 1,
               "blend": "/x/b.blend", "blend_sha256": "a" * 64,
               "inputs": []}, open(p, "w"))
    os.utime(p, (NOW - manifest_age_s, NOW - manifest_age_s))
    grid = RW._draft_grid(start, end, 3)
    for f in (grid if frames == "all" else grid[:frames]):
        fp = os.path.join(d, f"f_{f:04d}.png")
        open(fp, "wb").write(b"\x89PNG" + b"x" * 2000)
        os.utime(fp, (NOW - 60, NOW - 60))
    if checks:
        v = "PASS" if checks == "pass" else "FAIL"
        rec = {n: {"verdict": v} for n in RW.REQUIRED_DRAFT_CHECKS}
        json.dump({"unit": unit, "chunk": cid, "checks": rec},
                  open(os.path.join(d, "film-checks.json"), "w"))


# live shape: c06 complete, manifest older; c05 re-prepped later, complete
with tempfile.TemporaryDirectory() as root:
    chunk(root, "u3", "c06", 3462, 4084, manifest_age_s=20000)
    chunk(root, "u3", "c05", 2949, 3461, manifest_age_s=600)
    d = RW.draft_activity(root)
    print("activity", d.get("unit"), d.get("chunk"), d.get("state"),
          "latest", d.get("latest"))
    check("known-bad: latest chunk is c06 despite older manifest",
          (d.get("latest") or {}).get("chunk") == "c06"
          and (d.get("latest") or {}).get("state") == "finished"
          and (d.get("latest") or {}).get("frames_done") == 209,
          str(d.get("latest")))
    check("activity subject stays c05 (latest manifest, wake logic)",
          d.get("chunk") == "c05" and d.get("state") == "complete",
          str({k: d.get(k) for k in ("unit", "chunk", "state")}))

# numeric order, not lexical: c10 after c09; unit order: u4/c01 after u3/c06
with tempfile.TemporaryDirectory() as root:
    chunk(root, "u3", "c09", 1, 90, manifest_age_s=600)
    chunk(root, "u3", "c10", 91, 180, manifest_age_s=20000)
    d = RW.draft_activity(root)
    check("c10 is later than c09 (numeric, not lexical)",
          (d.get("latest") or {}).get("chunk") == "c10", str(d.get("latest")))
with tempfile.TemporaryDirectory() as root:
    chunk(root, "u3", "c06", 3462, 4084, manifest_age_s=600)
    chunk(root, "u4", "c01", 1, 680, manifest_age_s=20000)
    d = RW.draft_activity(root)
    check("u4/c01 is later than u3/c06 (unit order first)",
          (d.get("latest") or {}).get("unit") == "u4"
          and (d.get("latest") or {}).get("chunk") == "c01",
          str(d.get("latest")))

# unreadable latest manifest: named in latest, never silently skipped
with tempfile.TemporaryDirectory() as root:
    chunk(root, "u3", "c05", 2949, 3461, manifest_age_s=600)
    d7 = os.path.join(root, "u3", "c07")
    os.makedirs(d7)
    open(os.path.join(d7, "manifest.json"), "w").write("{not json")
    d = RW.draft_activity(root)
    check("unreadable newest chunk named as latest unreadable",
          (d.get("latest") or {}).get("chunk") == "c07"
          and (d.get("latest") or {}).get("state") == "unreadable",
          str(d.get("latest")))

# old chunk checks-FAIL (live c04 unit-gate FAIL, Hadi judgment) must not
# become a standing wake once a later chunk is the activity subject
with tempfile.TemporaryDirectory() as root:
    chunk(root, "u3", "c04", 2189, 2948, manifest_age_s=20000,
          checks="fail")
    chunk(root, "u3", "c06", 3462, 4084, manifest_age_s=600)
    d = RW.draft_activity(root)
    active, summary, _ = RW._draft_conditions(NOW, False, d, woken=[
        f"u3/c06@{d['manifest_sha256']}"])
    check("old c04 checks-FAIL raises no standing wake",
          not any("c04" in k for k in active), str(sorted(active)))
    check("summary carries latest c06 finished 209/209",
          (summary.get("latest") or {}).get("chunk") == "c06"
          and (summary.get("latest") or {}).get("frames_done") == 209,
          str(summary.get("latest")))

# no chunks / missing root stay state none, no latest invented
with tempfile.TemporaryDirectory() as root:
    check("empty tree: state none, latest none",
          RW.draft_activity(root) == {"state": "none", "latest": None})
check("missing root: state none, latest none",
      RW.draft_activity("/nonexistent/draft")
      == {"state": "none", "latest": None})

# live tree census: every manifest folder judged for latest selection
live = RW.draft_activity()
print("live activity", live.get("unit"), live.get("chunk"),
      live.get("state"), live.get("frames_done"),
      "/", live.get("frames_expected"))
print("live latest", live.get("latest"))
check("live latest chunk is u3/c06 finished 209/209",
      (live.get("latest") or {}).get("unit") == "u3"
      and (live.get("latest") or {}).get("chunk") == "c06"
      and (live.get("latest") or {}).get("state") == "finished"
      and (live.get("latest") or {}).get("frames_done") == 209
      and (live.get("latest") or {}).get("frames_expected") == 209,
      str(live.get("latest")))

print("FAILURES", fails if fails else "none")
sys.exit(1 if fails else 0)
