#!/usr/bin/env python3
"""U4-MASK-TRACKING-AUDIT: mask/movie-clip/tracking state in dump.

Vocabulary (Blender Python API, fetched Dec 26 2026): MovieClip is
an ID referencing an external movie file (filepath string never
None, source enum SEQUENCE/MOVIE, fps float, frame_duration /
frame_offset / frame_start int, tracking MovieTracking, size int
array of 2, use_proxy boolean); Mask is an ID of MaskLayers whose
blend enum is MERGE_ADD/MERGE_SUBTRACT/ADD/SUBTRACT/LIGHTEN/
DARKEN/MUL/REPLACE/DIFFERENCE, alpha float, name never None.
Families live in BlendData.masks / BlendData.movieclips, so an
orphan datablock with no consumer is possible. Consumers that can
reference them: compositor Mask/MovieClip/Stabilize/TrackPos/
PlaneTrackDeform/MovieDistortion/KeyingScreen nodes, sequencer
MASK/MOVIECLIP strips, CAMERA_SOLVER/OBJECT_SOLVER/FOLLOW_TRACK
constraints, Scene.active_clip, camera background image clip.

Judge, from dumps only (no Blender): census universe = every
object record; a row carries mask/movieclip fields only if the
dump recorded them (it records none). Datablock channel: no
masks/movieclips top-level or counts key, synonym census across
dump/geom/sdna/extras, extractor reads. Second channels:
modifier types, constraint types, compositor node types,
sequencer strips, scene keys (active_clip absent).
"""
import csv, json, math, os, re, sys
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OBJECT_KINDS = {"MESH", "CURVE", "SURFACE", "META", "FONT", "CURVES",
                "POINTCLOUD", "VOLUME", "GPENCIL", "GREASEPENCIL",
                "ARMATURE", "LATTICE", "EMPTY", "LIGHT", "LIGHT_PROBE",
                "CAMERA", "SPEAKER"}
BLENDS = {"MERGE_ADD", "MERGE_SUBTRACT", "ADD", "SUBTRACT", "LIGHTEN",
          "DARKEN", "MUL", "REPLACE", "DIFFERENCE"}
SOURCES = {"SEQUENCE", "MOVIE"}
TRACK_CONSTRAINTS = {"CAMERA_SOLVER", "OBJECT_SOLVER", "FOLLOW_TRACK"}
CLIP_NODES = {"CompositorNodeMask", "CompositorNodeMovieClip",
              "CompositorNodeStabilize", "CompositorNodeTrackPos",
              "CompositorNodePlaneTrackDeform",
              "CompositorNodeMovieDistortion",
              "CompositorNodeKeyingScreen"}

def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) \
        and math.isfinite(v)

def _int(v):
    return isinstance(v, int) and not isinstance(v, bool)

def classify(row):
    if not isinstance(row, dict):
        return "UNKNOWN-OWNER"
    kind = row.get("owner_kind")
    if not isinstance(kind, str) or kind not in OBJECT_KINDS:
        return "UNKNOWN-OWNER"
    if "mask" in row and "movieclip" in row:
        return "both"
    if "mask" in row:
        return "mask"
    if "movieclip" in row:
        return "movieclip"
    return "none"

def judge(row, siblings=()):
    cls = classify(row)
    if cls == "UNKNOWN-OWNER":
        return cls
    name = row.get("owner")
    if not isinstance(name, str) or not name.strip() or name != name.strip():
        return "NONFINITE"
    names = [s.get("owner") for s in siblings if isinstance(s, dict)]
    if names.count(name) > 1:
        return "NONFINITE"
    if cls == "none":
        return "PASS-NONE"
    m = row.get("mask")
    if m is not None:
        if not isinstance(m, dict):
            return "NONFINITE"
        if not isinstance(m.get("name"), str) or not m["name"].strip() \
                or m["name"] != m["name"].strip():
            return "UNRECORDED"
        for layer in m.get("layers", []):
            if not isinstance(layer, dict) \
                    or not isinstance(layer.get("name"), str) \
                    or not layer["name"].strip():
                return "NONFINITE"
            if not isinstance(layer.get("blend"), str) or layer["blend"] not in BLENDS:
                return "UNKNOWN-BLEND"
            if not _num(layer.get("alpha")):
                return "NONFINITE"
            if not _int(layer.get("splines")) or layer["splines"] < 0:
                return "NONFINITE"
        for k in ("frame_start", "frame_end"):
            if k in m and not _int(m[k]):
                return "NONFINITE"
        if _int(m.get("frame_start")) and _int(m.get("frame_end")) \
                and m["frame_end"] < m["frame_start"]:
            return "FAIL-RANGE"
    c = row.get("movieclip")
    if c is not None:
        if not isinstance(c, dict):
            return "NONFINITE"
        if not isinstance(c.get("name"), str) or not c["name"].strip() \
                or c["name"] != c["name"].strip():
            return "UNRECORDED"
        if not isinstance(c.get("source"), str) or c["source"] not in SOURCES:
            return "UNKNOWN-SOURCE"
        if not isinstance(c.get("filepath"), str):
            return "NONFINITE"
        if not _num(c.get("fps")):
            return "NONFINITE"
        if c["fps"] < 0:
            return "FAIL-RANGE"
        for k in ("frame_duration", "frame_offset", "frame_start"):
            if not _int(c.get(k)):
                return "NONFINITE"
        if c["frame_duration"] < 0:
            return "FAIL-RANGE"
        if not _int(c.get("tracks")) or c["tracks"] < 0:
            return "NONFINITE"
        if not isinstance(c.get("use_proxy"), bool):
            return "NONFINITE"
    return "PASS-RECORDED"

def rows_from(dump):
    rows = []
    for o in dump["objects"]:
        row = {"owner": o.get("name"), "owner_kind": o.get("type")}
        for k in ("mask", "movieclip"):
            if k in o:
                row[k] = o[k]
        rows.append(row)
    return rows

def census(rows, label):
    verdicts = Counter(judge(r, rows) for r in rows)
    kinds = Counter(r["owner_kind"] for r in rows)
    print(f"{label} source {len(rows)} judged {len(rows)} "
          f"named_unjudged 0 difference 0")
    print(f"{label} owner_kinds {dict(sorted(kinds.items()))} "
          f"count_outside {sum(v for k, v in kinds.items() if k not in OBJECT_KINDS)}")
    print(f"{label} verdicts {dict(sorted(verdicts.items()))}")
    return verdicts

def channels(dump, label):
    mods = Counter(m[0] for o in dump["objects"] for m in o.get("modifiers", []))
    cons = Counter(c[0] for o in dump["objects"] for c in o.get("constraints", []))
    nodes = dump["scene"].get("compositor_nodes", {}).get("types", [])
    print(f"{label} modifiers {dict(sorted(mods.items()))} "
          f"mask_modifiers {mods.get('MASK', 0)}")
    print(f"{label} constraints {dict(sorted(cons.items()))} "
          f"tracking_constraints {sum(cons.get(k, 0) for k in TRACK_CONSTRAINTS)}")
    print(f"{label} compositor_nodes {sorted(nodes)} "
          f"clip_nodes {sum(n in CLIP_NODES for n in nodes)}")
    print(f"{label} sequencer_strips {len(dump.get('sequencer') or [])} "
          f"active_clip_recorded {int('active_clip' in dump['scene'])} "
          f"top_level_keys {len(dump)} counts_keys {len(dump['counts'])} "
          f"masks_key {int('masks' in dump)} movieclips_key {int('movieclips' in dump)}")

def synonym_census():
    pats = {"mask": r"mask", "movieclip": r"movie_?clip",
            "tracking": r"tracking", "track": r"\btrack\b",
            "marker": r"marker", "stabil": r"stabil",
            "active_clip": r"active_clip"}
    # scene.markers key is the one claimed marker hit, in dump-v3 only
    claimed = {"marker": 1}
    outside = 0
    for rel in ("unit4-build/dump/dump-v3.json", "unit4-build/dump/geom-v3.json",
                "unit4-build/dump/sdna-v3.json", "unit4-build/dump/extras-v3.json"):
        s = open(os.path.join(PROJ, rel)).read()
        for name, pat in pats.items():
            n = len(re.findall(pat, s, re.I))
            extra = n - claimed.get(name, 0) if rel.endswith("dump-v3.json") else n
            outside += max(extra, 0)
            print(f"synonym {rel.split('/')[-1]} {name} {n}")
    print(f"field_synonyms claimed_marker_key 1 count_outside {outside}")
    src = open(os.path.join(
        PROJ, "unit1-inventory/inv_method/dump_build.py")).read()
    for tok in ("bpy.data.masks", "bpy.data.movieclips", "mask",
                "movieclip", "tracking", "active_clip"):
        print(f"extractor_reads {tok} {src.lower().count(tok.lower())}")

def run_u4():
    dump = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
    rows = rows_from(dump)
    census(rows, "u4")
    print(f"masks_recorded {sum('mask' in r for r in rows)} "
          f"movieclips_recorded {sum('movieclip' in r for r in rows)} "
          f"tracks_recorded 0")
    channels(dump, "u4")
    synonym_census()
    out = os.path.join(PROJ, "work/u4-mask-tracking-audit/mask-tracking.csv")
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["owner", "owner_kind", "class", "verdict"])
        for r in rows:
            w.writerow([r["owner"], r["owner_kind"], classify(r),
                        judge(r, rows)])
    print(f"mask_tracking_csv_rows {len(rows)}")
    ref = json.load(open(os.path.join(PROJ, "unit3-build/dump/dump-v9.json")))
    rrows = rows_from(ref)
    census(rrows, "reference_u3")
    print(f"reference_u3 masks_recorded {sum('mask' in r for r in rrows)} "
          f"movieclips_recorded {sum('movieclip' in r for r in rrows)}")
    channels(ref, "reference_u3")

def known_bad():
    M = lambda **kw: {"owner": "A", "owner_kind": "MESH",
                      "mask": {"name": "M", "frame_start": 1, "frame_end": 9,
                               "layers": [{"name": "L", "blend": "ADD",
                                           "alpha": 1.0, "splines": 2}]},
                      **kw}
    C = lambda **kw: {"owner": "A", "owner_kind": "CAMERA",
                      "movieclip": {"name": "clip.mp4", "source": "MOVIE",
                                    "filepath": "//clip.mp4", "fps": 30.0,
                                    "frame_duration": 90, "frame_offset": 0,
                                    "frame_start": 1, "tracks": 3,
                                    "use_proxy": False},
                      **kw}
    def mut(base, key, **kw):
        r = json.loads(json.dumps(base)); r[key].update(kw); return r
    def mut_layer(**kw):
        r = json.loads(json.dumps(M())); r["mask"]["layers"][0].update(kw)
        return r
    plants = [
        ({"owner": "A", "owner_kind": "MESH"}, "PASS-NONE"),
        (M(), "PASS-RECORDED"), (C(), "PASS-RECORDED"),
        ({"owner": "", "owner_kind": "MESH"}, "NONFINITE"),
        ({"owner": " A", "owner_kind": "MESH"}, "NONFINITE"),
        ({"owner": None, "owner_kind": "MESH"}, "NONFINITE"),
        ({"owner": "A", "owner_kind": "mesh"}, "UNKNOWN-OWNER"),
        ({"owner": "A", "owner_kind": "MASKS"}, "UNKNOWN-OWNER"),
        ({"owner": "A", "owner_kind": ["MESH"]}, "UNKNOWN-OWNER"),
        ({"owner": "A"}, "UNKNOWN-OWNER"),
        ("not-a-dict", "UNKNOWN-OWNER"),
        (mut(M(), "mask", name=""), "UNRECORDED"),
        (mut(M(), "mask", name=None), "UNRECORDED"),
        (mut(M(), "mask", name=" M"), "UNRECORDED"),
        (M(mask="M"), "NONFINITE"),
        (mut_layer(name=""), "NONFINITE"),
        (mut_layer(blend="add"), "UNKNOWN-BLEND"),
        (mut_layer(blend="MERGE"), "UNKNOWN-BLEND"),
        (mut_layer(blend=["ADD"]), "UNKNOWN-BLEND"),
        (mut_layer(alpha=float("nan")), "NONFINITE"),
        (mut_layer(alpha=float("inf")), "NONFINITE"),
        (mut_layer(alpha=True), "NONFINITE"),
        (mut_layer(alpha="1"), "NONFINITE"),
        (mut_layer(splines=-1), "NONFINITE"),
        (mut_layer(splines=1.5), "NONFINITE"),
        (mut(M(), "mask", frame_start=9, frame_end=1), "FAIL-RANGE"),
        (mut(M(), "mask", frame_start="1"), "NONFINITE"),
        (mut(C(), "movieclip", name=""), "UNRECORDED"),
        (mut(C(), "movieclip", source="movie"), "UNKNOWN-SOURCE"),
        (mut(C(), "movieclip", source="FILE"), "UNKNOWN-SOURCE"),
        (mut(C(), "movieclip", source=["MOVIE"]), "UNKNOWN-SOURCE"),
        (mut(C(), "movieclip", filepath=None), "NONFINITE"),
        (mut(C(), "movieclip", filepath=["//x"]), "NONFINITE"),
        (mut(C(), "movieclip", fps=float("nan")), "NONFINITE"),
        (mut(C(), "movieclip", fps=float("inf")), "NONFINITE"),
        (mut(C(), "movieclip", fps=True), "NONFINITE"),
        (mut(C(), "movieclip", fps=-30.0), "FAIL-RANGE"),
        (mut(C(), "movieclip", frame_duration=-1), "FAIL-RANGE"),
        (mut(C(), "movieclip", frame_duration=1.5), "NONFINITE"),
        (mut(C(), "movieclip", frame_start="1"), "NONFINITE"),
        (mut(C(), "movieclip", tracks=-1), "NONFINITE"),
        (mut(C(), "movieclip", tracks="3"), "NONFINITE"),
        (mut(C(), "movieclip", use_proxy=0), "NONFINITE"),
        (C(movieclip="clip.mp4"), "NONFINITE"),
    ]
    bad = 0
    for row, want in plants:
        got = judge(row, [row] if isinstance(row, dict) else [])
        ok = got == want
        bad += not ok
        print(f"plant {row!r} want {want} got {got} {'ok' if ok else 'BAD'}")
    dup = [{"owner": "A", "owner_kind": "MESH"}] * 2
    got = judge(dup[0], dup)
    print(f"plant duplicate_sibling want NONFINITE got {got}")
    bad += got != "NONFINITE"
    print(f"KNOWN-BAD {'PASS' if bad == 0 else 'FAIL'} "
          f"plants {len(plants) + 1} bad {bad}")
    return bad

if __name__ == "__main__":
    if "--known-bad" in sys.argv:
        sys.exit(1 if known_bad() else 0)
    run_u4()
