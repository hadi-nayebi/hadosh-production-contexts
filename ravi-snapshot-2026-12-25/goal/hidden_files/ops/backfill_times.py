#!/usr/bin/env python3
"""One-off (Dec 23, 2026): backfill started_at/finished_at on every block from evidence.
Sources: file mtimes under projects/section-zero-blender, agent spawn/complete times (agent.subagent_spawns).
Each time gets *_src (where it came from) and *_approx (true when inferred, e.g. a script's last edit ≈ start)."""
import json, os
P = os.path.expanduser("~/workspace/projects/section-zero-blender/")
OPS = os.path.dirname(os.path.abspath(__file__))
m = lambda f: int(os.path.getmtime(P + f))
# agent spawn / completion (epoch s) read from agent.subagent_spawns on Dec 23 01:20 EST
AG = {"coordinator": (1797998029, None), "consistency audit": (1798003105, 1798003588), "dashboard": (1798003046, 1798003512),
      "drive tidy (hold msg)": (1798003045, 1798003703), "production kit": (1798005005, 1798005212),
      "work-debt panel": (1798005005, 1798005091), "unit2 fix": (1797998181, 1798006226)}
E = {  # id: (start, start_src, start_approx, finish, finish_src, finish_approx)
 "A1": (m("unit1-final/scripts/music_probe.py"), "mtime unit1-final/scripts/music_probe.py (first audit script)", True,
        m("unit1-final/README.md"), "mtime unit1-final/README.md", False),
 "A2": (m("cut14-build/logs/u1_render_start"), "mtime cut14-build/logs/u1_render_start", False,
        m("cut14-build/logs/u1_render.log"), "mtime cut14-build/logs/u1_render.log (last write)", False),
 "A3": (m("cut14-build/logs/u4_render_start"), "mtime cut14-build/logs/u4_render_start", False,
        m("cut14-build/logs/u4_actor.log"), "mtime cut14-build/logs/u4_actor.log (last write)", False),
 "A4": (m("cut14-build/logs/status"), "mtime cut14-build/logs/status (renders finished)", True,
        m("cut14-build/logs/assemble.log"), "mtime cut14-build/logs/assemble.log", False),
 "A5": (m("cut14-build/scripts/run_renders2.sh"), "mtime cut14-build/scripts/run_renders2.sh", True,
        m("cut14-build/logs/status2"), "mtime cut14-build/logs/status2", False),
 "A6": (m("cut14-build/logs/assemble2.log"), "mtime cut14-build/logs/assemble2.log (Cut 14 assembled, QA starts)", True, None, "", False),
 "C1": (AG["coordinator"][0], "coordinator spawn (agent.subagent_spawns)", True, None, None, None),
 "D1": (m("unit2-ravi-v1/scripts/diff_scan.py"), "mtime unit2-ravi-v1/scripts/diff_scan.py", True,
        m("unit2-ravi-v1/logs/inventory.json"), "mtime unit2-ravi-v1/logs/inventory.json", False),
 "D2": (m("unit2-ravi-v1/logs/inventory.json"), "after inventory.json", True,
        m("unit2-ravi-v1/logs/doc_upload1.json"), "mtime unit2-ravi-v1/logs/doc_upload1.json", False),
 "D3": (m("unit2-ravi-v1/scripts/render_segments.sh"), "mtime unit2-ravi-v1/scripts/render_segments.sh", True,
        m("unit2-ravi-v1/Unit-02-Ravi-v1.mp4"), "mtime Unit-02-Ravi-v1.mp4 (first)", False),
 "D4": (m("unit2-ravi-v1/Unit-02-Ravi-v1.mp4"), "after first Unit-02-Ravi-v1.mp4", True,
        m("unit2-ravi-v1/changes-log.csv"), "mtime unit2-ravi-v1/changes-log.csv", True),
 "D5": (m("unit2-ravi-v1/scripts/render_segments_pass2.sh"), "mtime render_segments_pass2.sh", True,
        m("unit2-ravi-v1/logs/render_times.csv.pass2"), "mtime logs/render_times.csv.pass2", False),
 "D6": (m("unit2-ravi-v1/logs/doc_upload1.json"), "after first Doc upload (outside root)", True,
        m("unit2-ravi-v1/logs/doc_upload_infolder.json"), "mtime logs/doc_upload_infolder.json", False),
 "D7": (m("unit2-ravi-v1/logs/apply_u2v1_pass1.json"), "mtime logs/apply_u2v1_pass1.json (merged pass begins)", True, None, "", False),
 "D9": (AG["production kit"][0], "production kit spawn", False, AG["production kit"][1], "production kit completed", False),
 "E1": (None, None, None, None, None, None),
 "F1": (AG["dashboard"][0], "dashboard builder spawn", False, AG["dashboard"][1], "dashboard builder completed", False),
 "F2": (AG["work-debt panel"][0], "work-debt panel spawn", False, AG["work-debt panel"][1], "work-debt panel completed", False),
 "G1": (AG["consistency audit"][0], "consistency audit spawn", False, AG["consistency audit"][1], "consistency audit completed", False),
}
plan = json.load(open(os.path.join(OPS, "plan.json")))
for b in plan["blocks"]:
    e = E.get(b["id"])
    if b["status"] == "waiting":
        b["started_at"] = b["finished_at"] = None
        continue
    if e:
        s, ss, sa, f, fs, fa = e
        if s is not None:
            b["started_at"], b["started_src"], b["started_approx"] = s, ss, sa
        if f is not None:
            b["finished_at"], b["finished_src"], b["finished_approx"] = f, fs, fa
    for k in ("started", "finished"):
        if b.get(k + "_at") and k + "_src" not in b:
            b[k + "_src"] = "ops dashboard builder estimate (00:24 EST) from logs"; b[k + "_approx"] = True
    if b["id"] == "D7":
        b["note"] = (b.get("note", "") + " | Evidence 01:20: unit2 fix worker (0f0be4e0) ended 'errored' at 01:10 EST "
                     "(agent.subagent_spawns); last outputs exit_plan.json/apply_u2v1.json 00:58, assemble_v1.py 00:59. Check who continues D7.").strip(" |")
json.dump(plan, open(os.path.join(OPS, "plan.json"), "w"), indent=1)
for b in plan["blocks"]:
    print(b["id"], b["status"], b.get("started_at"), b.get("finished_at"), b.get("started_approx"), b.get("finished_approx"))
