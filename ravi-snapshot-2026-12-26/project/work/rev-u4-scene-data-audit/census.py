#!/usr/bin/env python3
"""REV-U4-SCENE-DATA-AUDIT independent census + unseen plants."""
import csv, importlib.util, json, os, shutil, subprocess, sys, tempfile
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
spec = importlib.util.spec_from_file_location(
    "audit", os.path.join(PROJ, "work/u4-scene-data-audit/audit.py"))
audit = importlib.util.module_from_spec(spec); spec.loader.exec_module(audit)

u4 = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
u3 = json.load(open(os.path.join(PROJ, "unit3-build/dump/dump-v9.json")))

for tag, dump, exp, unit in (("u4", u4, [1, 1962], "4"),
                             ("u3ref", u3, [1, 4084], "3")):
    rows, ctx = audit.rows_for(dump, exp, unit)
    judged = [r for r in rows if r["verdict"] != "ABSENT-UNRECORDED"]
    unjudged = [r for r in rows if r["verdict"] == "ABSENT-UNRECORDED"]
    print(tag, "source", len(rows), "judged", len(judged),
          "named_unjudged", len(unjudged),
          "difference", len(rows) - len(judged) - len(unjudged))
    print(tag, "verdicts", dict(sorted(Counter(r["verdict"] for r in rows).items())))
    print(tag, "scene_keys", len(dump["scene"]), "frames", dump.get("frames"),
          "fps", dump["scene"].get("fps"), "camera", dump["scene"].get("camera"))
    mk = dump["scene"].get("markers") or []
    print(tag, "markers", len(mk), "first", mk[0] if mk else None,
          "last", mk[-1] if mk else None)
    print(tag, "view_layers", dump["scene"].get("view_layers"))
    print(tag, "handlers", {k: len(v) for k, v in
          (dump["scene"].get("handlers") or {}).items()})
    print(tag, "absent_present_in_scene_or_top",
          [f for f in audit.ABSENT_CLAIMED if f in dump["scene"] or f in dump])

# absent names anywhere in the whole dump file text
raw = open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")).read()
print("absent_name_hits_in_dump_v3_text",
      {f: raw.count('"%s"' % f) for f in audit.ABSENT_CLAIMED})
# extractor source: does it record any absent field?
src = open(os.path.join(PROJ, "unit1-inventory/inv_method/dump_build.py")).read()
print("extractor_mentions_absent",
      {f: src.count(f) for f in audit.ABSENT_CLAIMED if src.count(f)})
print("extractor_records", {k: src.count(k) for k in
      ("frame_start", "frame_end", "fps", "markers", "view_layers")})
# synonym census recount via builder function
syn = audit.synonym_census(u4)
print("synonym_keys", len(syn[0]), "count_outside", len(syn[1]))
print("synonym_outside", syn[1])
# CSV agreement
rows = list(csv.DictReader(open(os.path.join(
    PROJ, "work/u4-scene-data-audit/scene-fields.csv"))))
print("csv_rows", len(rows), "csv_verdicts",
      dict(sorted(Counter(r["verdict"] for r in rows).items())))

# unseen plants through classify()+judge() / absent_value_judge
ctx = {"expected_frames": [1, 1962], "unit": "4",
       "camera_names": {"Camera | Wide"}, "world_name": "Atelier"}
plants = [
    ("field fpsBase", audit.judge("fpsBase", 1.0, True, ctx)),
    ("field frame-step", audit.judge("frame-step", 1, True, ctx)),
    ("field unitSystem", audit.judge("unitSystem", "METRIC", True, ctx)),
    ("field FPS upper", audit.judge("FPS", 30, True, ctx)),
    ("unit_system metric lower", audit.absent_value_judge("unit_system", "metric")),
    ("unit_system NONE", audit.absent_value_judge("unit_system", "NONE")),
    ("gravity -9.8", audit.absent_value_judge("gravity", [0.0, 0.0, -9.8])),
    ("gravity tuple", audit.absent_value_judge("gravity", (0.0, 0.0, -9.81))),
    ("fps_base 1001/1000", audit.absent_value_judge("fps_base", 1001/1000)),
    ("frame_current 0", audit.absent_value_judge("frame_current", 0)),
    ("frame_current -5", audit.absent_value_judge("frame_current", -5)),
    ("active_view_layer blank", audit.absent_value_judge("active_view_layer", "  ")),
    ("fps 30.0 float", audit.judge("fps", 30.0, True, ctx)),
    ("engine cycles lower", audit.judge("engine", "cycles", True, ctx)),
    ("res short", audit.judge("res", [1280, 720], True, ctx)),
    ("name blank", audit.judge("name", "  ", True, ctx)),
    ("handlers render_pre", audit.judge("handlers",
        {"load_post": ["x"], "render_pre": ["y"]}, True, ctx)),
    ("markers equal frames", audit.judge("markers",
        [["B036", 1, None], ["B037", 1, None]], True, ctx)),
    ("view_layers use missing", audit.judge("view_layers",
        [["ViewLayer"]], True, ctx)),
    ("custom_props unit str", audit.judge("custom_props",
        {"unit": "4"}, True, ctx)),
]
for name, verdict in plants:
    print("plant", name, "->", verdict)

# scratch rerun of builder audit, diff logs + csv
with tempfile.TemporaryDirectory() as td:
    for f in ("audit.py",):
        shutil.copyfile(os.path.join(PROJ, "work/u4-scene-data-audit", f),
                        os.path.join(td, f))
    r = subprocess.run([sys.executable, os.path.join(td, "audit.py")],
                       capture_output=True, text=True)
    print("scratch_rc", r.returncode)
    for f in ("run.log", "known-bad.log", "scene-fields.csv"):
        new = open(os.path.join(td, f), "rb").read() if os.path.exists(
            os.path.join(td, f)) else b"MISSING"
        old = open(os.path.join(PROJ, "work/u4-scene-data-audit", f), "rb").read()
        print("scratch_diff_empty", f, new == old)
