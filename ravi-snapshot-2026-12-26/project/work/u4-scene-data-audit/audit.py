#!/usr/bin/env python3
"""U4-SCENE-DATA-AUDIT: read-only census of scene-level fields.

Universe: one row per claimed scene field. Recorded rows are every
top-level key of dump['scene'] plus dump['frames'] and dump['blender'];
absent rows are the task-named Blender scene fields the extractor
(unit1-inventory/inv_method/dump_build.py) never records. Same
classify()+judge() on Unit 4, locked Unit 3 source, and plants.
"""
import csv, json, math, os, re, sys
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
U4 = os.path.join(PROJ, "unit4-build/dump/dump-v3.json")
U3 = os.path.join(PROJ, "unit3-build/dump/dump-v9.json")
OUT = os.path.dirname(os.path.abspath(__file__))

# Blender Scene / RenderSettings / UnitSettings fields the task names.
# Recorded by the extractor: frames (=frame_start/frame_end), fps,
# camera, markers, view_layers. Everything else here is absent.
ABSENT_CLAIMED = ["frame_step", "frame_current", "fps_base",
                  "unit_system", "scale_length", "gravity",
                  "use_simplify", "scene_count", "active_view_layer",
                  "use_preview_range", "frame_preview_start",
                  "frame_preview_end"]
UNIT_SYSTEMS = {"NONE", "METRIC", "IMPERIAL"}
NUMERIC = {"fps", "exposure", "gamma"}
BOOLS = {"compositor", "motion_blur", "film_transparent"}
STRINGS = {"name", "engine", "view_transform", "look", "camera", "world"}
# fields whose value another audit owns in depth; judged here only for
# recorded shape + contract value, owner named in the row
OWNED_ELSEWHERE = {"engine": "render-settings", "res": "render-settings",
                   "view_transform": "world", "look": "world",
                   "exposure": "world", "gamma": "world",
                   "compositor": "compositor", "cycles": "render-settings",
                   "compositor_nodes": "compositor",
                   "view_layer_collections": "collection-visibility",
                   "render_post": "sequencer/compositor",
                   "world": "world", "motion_blur": "render-settings",
                   "film_transparent": "world"}
CONTRACT = {"engine": "CYCLES", "res": [1280, 720, 100], "fps": 30,
            "view_transform": "Standard", "look": "None",
            "exposure": 0.0, "gamma": 1.0, "motion_blur": False,
            "film_transparent": False}


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) \
        and math.isfinite(v)


def classify(field, present):
    if not isinstance(field, str):
        return "unknown-field"
    if field in ABSENT_CLAIMED:
        return "absent-claimed" if not present else "absent-now-recorded"
    if field in NUMERIC:
        return "numeric"
    if field in BOOLS:
        return "bool"
    if field in STRINGS:
        return "string"
    if field in ("frames", "res", "markers", "view_layers", "handlers",
                 "custom_props", "anim", "blender", "cycles",
                 "compositor_nodes", "view_layer_collections",
                 "render_post"):
        return field
    return "unknown-field"


def judge(field, value, present, ctx):
    """ctx: expected_frames [f0,f1], unit str, camera_names set,
    world_name. Returns verdict string; never raises on bad shapes."""
    kind = classify(field, present)
    if kind == "unknown-field":
        return "UNKNOWN-FIELD"
    if not present:
        # a missing claimed field is named absent, never clean
        return "ABSENT-UNRECORDED"
    if kind == "absent-now-recorded":
        return "FAIL-NOW-RECORDED-UNJUDGED"
    if kind == "numeric":
        if not is_num(value):
            return "NONFINITE"
        if field in CONTRACT and value != CONTRACT[field]:
            return "FAIL-CONTRACT"
        return "PASS"
    if kind == "bool":
        if not isinstance(value, bool):
            return "NONFINITE"
        if field in CONTRACT and value != CONTRACT[field]:
            return "FAIL-CONTRACT"
        return "PASS"
    if kind == "string":
        if not isinstance(value, str) or not value.strip():
            return "NONFINITE"
        if field in CONTRACT and value != CONTRACT[field]:
            return "FAIL-CONTRACT"
        if field == "camera" and value not in ctx["camera_names"]:
            return "FAIL-CAMERA-MISSING"
        if field == "world" and value != ctx["world_name"]:
            return "FAIL-WORLD-MISMATCH"
        return "PASS"
    if kind == "frames":
        if not (isinstance(value, list) and len(value) == 2
                and all(is_num(v) and float(v).is_integer() for v in value)):
            return "NONFINITE"
        if value[1] < value[0]:
            return "FAIL-FRAME-RANGE"
        if list(value) != list(ctx["expected_frames"]):
            return "FAIL-CONTRACT"
        return "PASS"
    if kind == "res":
        if not (isinstance(value, list) and len(value) == 3
                and all(is_num(v) for v in value)):
            return "NONFINITE"
        return "PASS" if list(value) == CONTRACT["res"] else "FAIL-CONTRACT"
    if kind == "markers":
        if not isinstance(value, list):
            return "NONFINITE"
        names, frames = [], []
        for m in value:
            if not (isinstance(m, list) and len(m) == 3
                    and isinstance(m[0], str) and m[0].strip()
                    and is_num(m[1]) and float(m[1]).is_integer()
                    and (m[2] is None or isinstance(m[2], str))):
                return "NONFINITE"
            names.append(m[0]); frames.append(int(m[1]))
        if len(set(names)) != len(names):
            return "FAIL-MARKER-DUPLICATE"
        if frames != sorted(frames) or len(set(frames)) != len(frames):
            return "FAIL-MARKER-ORDER"
        f0, f1 = ctx["expected_frames"]
        if frames and (frames[0] < f0 or frames[-1] > f1):
            return "FAIL-MARKER-RANGE"
        return "PASS"
    if kind == "view_layers":
        if not isinstance(value, list) or not value:
            return "NONFINITE"
        names = []
        for v in value:
            if not (isinstance(v, list) and len(v) == 2
                    and isinstance(v[0], str) and v[0].strip()
                    and isinstance(v[1], bool)):
                return "NONFINITE"
            names.append(v[0])
        if len(set(names)) != len(names):
            return "FAIL-LAYER-DUPLICATE"
        return "PASS"
    if kind == "handlers":
        if not isinstance(value, dict):
            return "NONFINITE"
        for k, v in value.items():
            if not (isinstance(v, list)
                    and all(isinstance(x, str) for x in v)):
                return "NONFINITE"
            if k != "load_post" and v:
                return "FAIL-HANDLER-PRESENT"
        return "PASS"
    if kind == "custom_props":
        if not isinstance(value, dict):
            return "NONFINITE"
        if value.get("unit") != ctx["unit"]:
            return "FAIL-UNIT-PROP"
        return "PASS"
    if kind == "anim":
        return "PASS" if value is None else "FAIL-SCENE-ANIMATED"
    if kind == "blender":
        return "PASS" if value == "4.3.2" else "FAIL-CONTRACT"
    # cycles / compositor_nodes / view_layer_collections / render_post:
    # recorded shape only; value owned by the named audit
    if not isinstance(value, dict):
        return "NONFINITE"
    return "PASS-OWNED-ELSEWHERE"


def absent_value_judge(field, value):
    """Judge a value for an absent-claimed field (plants + GEN check
    shape): what the built-scene read-back must refuse."""
    if field == "frame_step":
        if not is_num(value) or not float(value).is_integer():
            return "NONFINITE"
        return "PASS" if value == 1 else "FAIL-CONTRACT"
    if field == "fps_base":
        if not is_num(value):
            return "NONFINITE"
        return "PASS" if value == 1.0 else "FAIL-CONTRACT"
    if field == "unit_system":
        if not isinstance(value, str) or value not in UNIT_SYSTEMS:
            return "UNKNOWN-UNIT-SYSTEM"
        return "PASS" if value == "METRIC" else "FAIL-CONTRACT"
    if field == "scale_length":
        if not is_num(value):
            return "NONFINITE"
        return "PASS" if value == 1.0 else "FAIL-CONTRACT"
    if field == "gravity":
        if not (isinstance(value, list) and len(value) == 3
                and all(is_num(v) for v in value)):
            return "NONFINITE"
        return "PASS" if list(value) == [0.0, 0.0, -9.81] else "FAIL-CONTRACT"
    if field in ("use_simplify", "use_preview_range"):
        if not isinstance(value, bool):
            return "NONFINITE"
        return "PASS" if value is False else "FAIL-CONTRACT"
    if field == "scene_count":
        if not is_num(value) or not float(value).is_integer():
            return "NONFINITE"
        return "PASS" if value == 1 else "FAIL-CONTRACT"
    if field in ("frame_current", "frame_preview_start", "frame_preview_end"):
        if not is_num(value) or not float(value).is_integer():
            return "NONFINITE"
        return "PASS"
    if field == "active_view_layer":
        if not isinstance(value, str) or not value.strip():
            return "NONFINITE"
        return "PASS"
    return "UNKNOWN-FIELD"


def rows_for(dump, expected_frames, unit):
    scene = dump["scene"]
    ctx = {"expected_frames": expected_frames, "unit": unit,
           "camera_names": {o["name"] for o in dump["objects"]
                            if o.get("type") == "CAMERA"},
           "world_name": dump["world"]["name"]}
    rows = []
    recorded = [("frames", dump.get("frames")), ("blender", dump.get("blender"))]
    recorded += [(k, scene[k]) for k in sorted(scene)]
    for field, value in recorded:
        rows.append({"field": field, "present": 1,
                     "kind": classify(field, True),
                     "verdict": judge(field, value, True, ctx),
                     "value": json.dumps(value)[:120],
                     "owner": OWNED_ELSEWHERE.get(field, "scene-data")})
    for field in ABSENT_CLAIMED:
        present = field in scene or field in dump
        rows.append({"field": field, "present": int(present),
                     "kind": classify(field, present),
                     "verdict": judge(field, scene.get(field), present, ctx),
                     "value": "", "owner": "scene-data"})
    return rows, ctx


def synonym_census(dump):
    """Scene-ish key spellings anywhere in the dump, outside claimed."""
    claimed = set(ABSENT_CLAIMED) | NUMERIC | BOOLS | STRINGS | {
        "frames", "res", "markers", "view_layers", "handlers",
        "custom_props", "anim", "blender", "cycles", "compositor_nodes",
        "view_layer_collections", "render_post", "scene"}
    pat = re.compile(r"(frame|fps|unit|grav|simpl|marker|scene|preview|"
                     r"step|scale_length)", re.I)
    found = Counter()
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str) and pat.search(k):
                    found[k] += 1
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(dump)
    outside = {k: c for k, c in sorted(found.items()) if k not in claimed}
    return found, outside


def summary(tag, rows):
    verdicts = Counter(r["verdict"] for r in rows)
    absent = sum(1 for r in rows if r["verdict"] == "ABSENT-UNRECORDED")
    judged = len(rows) - absent
    print(f"{tag} source {len(rows)} judged {judged} "
          f"named_unjudged {absent} difference {len(rows)-judged-absent}")
    print(f"{tag} verdicts " + " ".join(f"{k} {v}" for k, v in
                                        sorted(verdicts.items())))
    return verdicts


def known_bad():
    ctx = {"expected_frames": [1, 1962], "unit": "4",
           "camera_names": {"Camera | Wide → Tray"}, "world_name": "Atelier"}
    plants = [
        # (field, value, present, expected) through classify+judge
        ("fps", 30, True, "PASS"), ("fps", float("nan"), True, "NONFINITE"),
        ("fps", float("inf"), True, "NONFINITE"),
        ("fps", True, True, "NONFINITE"), ("fps", "30", True, "NONFINITE"),
        ("fps", 24, True, "FAIL-CONTRACT"),
        ("fps", None, False, "ABSENT-UNRECORDED"),
        ("frames", [1, 1962], True, "PASS"),
        ("frames", [1962, 1], True, "FAIL-FRAME-RANGE"),
        ("frames", [1, 1908], True, "FAIL-CONTRACT"),
        ("frames", [1.5, 1962], True, "NONFINITE"),
        ("frames", "1-1962", True, "NONFINITE"),
        ("camera", "Camera | Wide → Tray", True, "PASS"),
        ("camera", "Camera | Missing", True, "FAIL-CAMERA-MISSING"),
        ("camera", "", True, "NONFINITE"),
        ("markers", [["B036", 1, None], ["B037", 141, None]], True, "PASS"),
        ("markers", [["B036", 1, None], ["B036", 9, None]], True,
         "FAIL-MARKER-DUPLICATE"),
        ("markers", [["B037", 141, None], ["B036", 1, None]], True,
         "FAIL-MARKER-ORDER"),
        ("markers", [["B048", 9999, None]], True, "FAIL-MARKER-RANGE"),
        ("markers", [["B036", "1", None]], True, "NONFINITE"),
        ("view_layers", [["ViewLayer", True]], True, "PASS"),
        ("view_layers", [["ViewLayer", 1]], True, "NONFINITE"),
        ("view_layers", [["A", True], ["A", False]], True,
         "FAIL-LAYER-DUPLICATE"),
        ("view_layers", [], True, "NONFINITE"),
        ("handlers", {"load_post": ["_on_blendfile_load_post"],
                      "frame_change_pre": []}, True, "PASS"),
        ("handlers", {"frame_change_pre": ["evil"]}, True,
         "FAIL-HANDLER-PRESENT"),
        ("custom_props", {"unit": "4"}, True, "PASS"),
        ("custom_props", {"unit": "3"}, True, "FAIL-UNIT-PROP"),
        ("anim", None, True, "PASS"), ("anim", {"x": 1}, True,
         "FAIL-SCENE-ANIMATED"),
        ("frame_strt", 1, True, "UNKNOWN-FIELD"),
        (["fps"], 30, True, "UNKNOWN-FIELD"),
        ("frame_step", None, False, "ABSENT-UNRECORDED"),
        ("unit_system", None, False, "ABSENT-UNRECORDED"),
    ]
    absent_plants = [
        ("frame_step", 1, "PASS"), ("frame_step", 0, "FAIL-CONTRACT"),
        ("frame_step", -1, "FAIL-CONTRACT"), ("frame_step", "1", "NONFINITE"),
        ("fps_base", 1.0, "PASS"), ("fps_base", 0, "FAIL-CONTRACT"),
        ("fps_base", float("nan"), "NONFINITE"),
        ("unit_system", "METRIC", "PASS"),
        ("unit_system", "IMPERIAL", "FAIL-CONTRACT"),
        ("unit_system", "METRICS", "UNKNOWN-UNIT-SYSTEM"),
        ("unit_system", "Metric", "UNKNOWN-UNIT-SYSTEM"),
        ("unit_system", "METRIC ", "UNKNOWN-UNIT-SYSTEM"),
        ("scale_length", 1.0, "PASS"), ("scale_length", 0, "FAIL-CONTRACT"),
        ("scale_length", float("inf"), "NONFINITE"),
        ("gravity", [0.0, 0.0, -9.81], "PASS"),
        ("gravity", [0, 0, float("nan")], "NONFINITE"),
        ("gravity", "down", "NONFINITE"),
        ("use_simplify", False, "PASS"), ("use_simplify", True,
         "FAIL-CONTRACT"), ("use_simplify", 0, "NONFINITE"),
        ("scene_count", 1, "PASS"), ("scene_count", 2, "FAIL-CONTRACT"),
        ("scene_count", "1", "NONFINITE"),
    ]
    bad = 0
    for field, value, present, want in plants:
        got = judge(field, value, present, ctx)
        if got != want:
            bad += 1
            print(f"PLANT BAD {field!r} {value!r} got {got} want {want}")
    for field, value, want in absent_plants:
        got = absent_value_judge(field, value)
        if got != want:
            bad += 1
            print(f"PLANT BAD {field!r} {value!r} got {got} want {want}")
    total = len(plants) + len(absent_plants)
    print(f"KNOWN-BAD {'PASS' if bad == 0 else 'FAIL'} plants {total} bad {bad}")
    # reference: locked Unit 3 source through the same judge
    u3 = json.load(open(U3))
    rows, _ = rows_for(u3, [1, 4084], "3")
    summary("reference_u3_source", rows)
    print("reference markers", len(u3["scene"]["markers"]),
          "view_layers", json.dumps(u3["scene"]["view_layers"]),
          "frames", u3["frames"], "fps", u3["scene"]["fps"])
    return 0 if bad == 0 else 1


def run_u4():
    dump = json.load(open(U4))
    rows, ctx = rows_for(dump, [1, 1962], "4")
    with open(os.path.join(OUT, "scene-fields.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["field", "present", "kind",
                                          "verdict", "owner", "value"])
        w.writeheader(); w.writerows(rows)
    summary("u4", rows)
    print("scene_fields_csv_rows", len(rows))
    print("recorded_fields", sum(r["present"] for r in rows),
          "absent_fields", sum(1 for r in rows if not r["present"]))
    print("absent_names", ",".join(r["field"] for r in rows
                                   if not r["present"]))
    s = dump["scene"]
    print("frames", dump["frames"], "frame_count",
          dump["frames"][1] - dump["frames"][0] + 1, "fps", s["fps"],
          "duration_s", round((dump["frames"][1]-dump["frames"][0]+1)/s["fps"], 4))
    print("scene_name", s["name"], "camera", s["camera"],
          "camera_objects", len(ctx["camera_names"]))
    print("markers", len(s["markers"]), "first", s["markers"][0],
          "last", s["markers"][-1],
          "marker_cameras", sum(1 for m in s["markers"] if m[2]))
    print("view_layers", json.dumps(s["view_layers"]),
          "layers_use_true", sum(1 for v in s["view_layers"] if v[1]))
    print("handlers", json.dumps(s["handlers"]))
    print("custom_props_keys", ",".join(sorted(s["custom_props"])),
          "unit_prop", s["custom_props"].get("unit"),
          "preceding_frames", s["custom_props"].get("preceding frames"),
          "lead_frames", s["custom_props"].get("lead_frames"))
    # extractor agreement: geom/sdna/extras scene records
    for name in ("geom-v3.json", "sdna-v3.json"):
        d = json.load(open(os.path.join(PROJ, "unit4-build/dump", name)))
        sc = d["scene"]
        print(name, "frame_start", sc["frame_start"], "frame_end",
              sc["frame_end"], "frame_current", sc["frame_current"],
              "fps", sc["fps"],
              "agree", int(sc["frame_start"] == dump["frames"][0]
                           and sc["frame_end"] == dump["frames"][1]
                           and sc["fps"] == s["fps"]))
    ex = json.load(open(os.path.join(PROJ, "unit4-build/dump/extras-v3.json")))
    print("extras-v3.json frame_start", ex["frame_start"], "frame_end",
          ex["frame_end"], "fps", ex["fps"],
          "agree", int(ex["frame_start"] == dump["frames"][0]
                       and ex["frame_end"] == dump["frames"][1]
                       and ex["fps"] == s["fps"]))
    found, outside = synonym_census(dump)
    print("synonym_keys", len(found), "count_outside", len(outside))
    for k, c in outside.items():
        print("synonym_outside", k, c)
    return 0


if __name__ == "__main__":
    if "--known-bad" in sys.argv:
        sys.exit(known_bad())
    sys.exit(run_u4())
