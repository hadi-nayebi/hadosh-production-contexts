import sys
sys.path.insert(0, "/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops")
import jobsdb

def fn(d):
    for j in d["jobs"]:
        if j["id"] == "REV-U4-C1-G11-FIX":
            j["status"] = "done"
            j["method_verdict"] = "shortcut"
            j["finished_at"] = "2026-12-26T19:10:00-05:00"
            j["actual_min"] = 27.6
            j["overrun_cause"] = ("cpulock queue beside C2 render: probe runs waited "
                                  "(222.3s one wait printed in probe2.log; two full "
                                  "gate-variant runs ~7.6+4.6 min wall) plus independent "
                                  "declared-kit-geometry variant the builder proof lacked")
            j["outputs"] = ["work/rev-u4-c1-g11-fix/README.md",
                            "work/rev-u4-c1-g11-fix/probe.log",
                            "work/rev-u4-c1-g11-fix/probe2.log"]
            j["spelling_shape_evidence"] = {
                "claim": "fill census paths are exactly the 19 declared entries "
                         "(13 tip_z, 4 Word location x/y channels, 2 layout loc)",
                "census": {"command": "python3 work/rev-u4-c1-g11-fix/probe.py",
                           "cwd": "PROJ", "count_outside": 0,
                           "log": "work/rev-u4-c1-g11-fix/probe.log"},
                "unseen_plant": {
                    "spelling": "declared kit tilt geometry (tip XY datum, Head inset "
                                "plan head_len, q draw-on) instead of proof hybrid "
                                "GEN XY + v3 head Z",
                    "outcome": "flagged",
                    "result": "G11 FAIL 5 pairs (houseboat vs longship settled -17.5px "
                              "f187 etc); corrected tip_z still FAIL 4; must-fix 1"}}
            j["review_note"] = ("shortcut: 1 must-fix (a+c) proof geometry != declared kit "
                                "geometry; declared tilt FAILs G11 5 pairs, corrected "
                                "tip_z FAILs 4. Design direction, tray infeasibility, "
                                "baseline 12, hybrid PASS worst settled 10.0/moving 8.9, "
                                "known-bads 5/8/2, tip_z fit <=0.009828u, XY-only offsets, "
                                "exact census, C2/C3 moved-card 28.4/35.0 all verified. "
                                "Redo: prove the geometry the kit will build (plan "
                                "head_len, q, stated tip_z interpolation). Evidence "
                                "work/rev-u4-c1-g11-fix/README.md; lesson in "
                                "section_zero_unit_upgrade card clearance line.")
jobsdb.update(fn)
print("closed")
