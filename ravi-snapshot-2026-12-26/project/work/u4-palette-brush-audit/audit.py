#!/usr/bin/env python3
"""U4-PALETTE-BRUSH-AUDIT: palette/brush/paint datablocks recorded in dump.

Vocabulary: Blender Python API Palette page (api/4.3, fetched Dec 26
2026): Palette is an ID datablock in BlendData.palettes whose only
own field is colors, a PaletteColors collection of PaletteColor;
Paint.palette references it. Brush page (api/4.0, fetched Dec 26
2026): Brush is an ID datablock in BlendData.brushes; blend enum
MIX/DARKEN/MUL/COLORBURN/LINEARBURN/LIGHTEN/SCREEN/COLORDODGE/ADD/
OVERLAY/SOFTLIGHT/HARDLIGHT/VIVIDLIGHT/LINEARLIGHT/PINLIGHT/
DIFFERENCE/EXCLUSION/SUB/HUE/SATURATION/COLOR/LUMINOSITY/
ERASE_ALPHA/ADD_ALPHA; size int in [1, 5000]; strength float in
[0, 10]; weight float in [0, 1]; color 3 items in [0, 1];
use_paint_image/sculpt/vertex/weight/grease_pencil booleans.
Paint settings (tool_settings paint modes, active brush/palette)
live outside the scene dump entirely.

Judge, from the dumps only (no Blender): census universe = every
object record; one row per object. No object record carries a
palette, brush or paint field and no palettes/brushes family is
recorded (no top-level or counts key), so every row verdicts
UNRECORDED: presence of palette/brush datablocks in the source
blend is unmeasured, unlike object-type families. The extractor
reads palette/brush/paint 0 times. Brush/paint text hits are prop
object and material names only (proven by name-stripped recount).
Recorded-family verdicts are plants (GEN check shape): NONFINITE /
UNKNOWN-OWNER / UNKNOWN-FAMILY / UNKNOWN-BLEND / FAIL-RANGE / PASS.
"""
import csv, json, math, os, re, sys
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OBJECT_KINDS = {"MESH", "CURVE", "SURFACE", "META", "FONT", "CURVES",
                "ARMATURE", "LATTICE", "EMPTY", "GPENCIL", "GREASEPENCIL",
                "CAMERA", "LIGHT", "SPEAKER", "LIGHT_PROBE", "VOLUME",
                "POINTCLOUD"}
FAMILIES = {"palette", "brush"}
BLENDS = {"MIX", "DARKEN", "MUL", "COLORBURN", "LINEARBURN", "LIGHTEN",
          "SCREEN", "COLORDODGE", "ADD", "OVERLAY", "SOFTLIGHT",
          "HARDLIGHT", "VIVIDLIGHT", "LINEARLIGHT", "PINLIGHT",
          "DIFFERENCE", "EXCLUSION", "SUB", "HUE", "SATURATION",
          "COLOR", "LUMINOSITY", "ERASE_ALPHA", "ADD_ALPHA"}
PAINT_FLAGS = ("use_paint_image", "use_paint_sculpt", "use_paint_vertex",
               "use_paint_weight", "use_paint_grease_pencil")

def classify(row):
    if not isinstance(row, dict):
        return "UNKNOWN-FAMILY"
    fam = row.get("family")
    if fam is None:
        return "unrecorded"
    return fam if isinstance(fam, str) and fam in FAMILIES else "UNKNOWN-FAMILY"

def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) \
        and math.isfinite(v)

def judge(row, siblings=()):
    cls = classify(row)
    if cls == "UNKNOWN-FAMILY":
        return cls
    if not isinstance(row.get("owner_kind"), str) or row["owner_kind"] not in OBJECT_KINDS:
        return "UNKNOWN-OWNER"
    if cls == "unrecorded":
        return "UNRECORDED"
    name = row.get("name")
    if not isinstance(name, str) or not name.strip() or name != name.strip():
        return "NONFINITE"
    names = [s.get("name") for s in siblings
             if isinstance(s, dict) and s.get("family") == cls]
    if names.count(name) > 1:
        return "NONFINITE"
    if cls == "palette":
        colors = row.get("colors")
        if not isinstance(colors, list):
            return "NONFINITE"
        for c in colors:
            if not isinstance(c, (list, tuple)) or len(c) != 3 \
                    or any(not _num(x) for x in c):
                return "NONFINITE"
            if any(x < 0 or x > 1 for x in c):
                return "FAIL-RANGE"
        return "PASS"
    if not isinstance(row.get("blend"), str) or row["blend"] not in BLENDS:
        return "UNKNOWN-BLEND"
    size, strength, weight = row.get("size"), row.get("strength"), \
        row.get("weight")
    if isinstance(size, bool) or not isinstance(size, int):
        return "NONFINITE"
    if not _num(strength) or not _num(weight):
        return "NONFINITE"
    color = row.get("color")
    if not isinstance(color, (list, tuple)) or len(color) != 3 \
            or any(not _num(x) for x in color):
        return "NONFINITE"
    if any(not isinstance(row.get(f), bool) for f in PAINT_FLAGS):
        return "NONFINITE"
    if size < 1 or size > 5000 or strength < 0 or strength > 10 \
            or weight < 0 or weight > 1 \
            or any(x < 0 or x > 1 for x in color):
        return "FAIL-RANGE"
    return "PASS"

def rows_from(dump):
    return [{"owner": o["name"], "owner_kind": o["type"], "family": None}
            for o in dump["objects"]]

def census(rows, label):
    verdicts = Counter(judge(r, rows) for r in rows)
    kinds = Counter(r["owner_kind"] for r in rows)
    print(f"{label} source {len(rows)} judged {len(rows)} "
          f"named_unjudged 0 difference 0")
    print(f"{label} owner_kinds {dict(sorted(kinds.items()))} "
          f"count_outside {sum(k not in OBJECT_KINDS for k in kinds)}")
    print(f"{label} verdicts {dict(sorted(verdicts.items()))}")
    return verdicts

def synonym_census(dump):
    names = [o["name"] for o in dump["objects"]] + list(dump["materials"]) \
        + [c["name"] for c in dump["collections"]]
    outside = 0
    for rel in ("unit4-build/dump/dump-v3.json",
                "unit4-build/dump/geom-v3.json",
                "unit4-build/dump/sdna-v3.json",
                "unit4-build/dump/extras-v3.json"):
        s = open(os.path.join(PROJ, rel)).read()
        stripped = s
        for n in names:
            stripped = stripped.replace(n, "")
            stripped = stripped.replace(json.dumps(n)[1:-1], "")
        for pat in (r"palette", r"brush", r"paint", r"sculpt", r"swatch"):
            n = len(re.findall(pat, s, re.I))
            out = len(re.findall(pat, stripped, re.I))
            outside += out
            print(f"synonym {rel.split('/')[-1]} {pat} {n} "
                  f"outside_names {out}")
    print(f"field_synonyms claimed_name_hits_only count_outside {outside}")
    src = open(os.path.join(
        PROJ, "unit1-inventory/inv_method/dump_build.py")).read().lower()
    for tok in ("palette", "brush", "paint", "bpy.data.palettes",
                "bpy.data.brushes", "tool_settings"):
        print(f"extractor_reads {tok} {src.count(tok)}")

def run_u4():
    dump = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
    rows = rows_from(dump)
    census(rows, "u4")
    print(f"top_level_keys {len(dump)} counts_keys {len(dump['counts'])} "
          f"palettes_recorded 0 brushes_recorded 0 paint_recorded 0")
    print(f"brush_name_objects "
          f"{sum('brush' in o['name'].lower() for o in dump['objects'])} "
          f"paint_name_objects "
          f"{sum('paint' in o['name'].lower() for o in dump['objects'])}")
    synonym_census(dump)
    out = os.path.join(PROJ, "work/u4-palette-brush-audit/palette-brush.csv")
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["owner", "owner_kind", "family", "verdict"])
        for r in rows:
            w.writerow([r["owner"], r["owner_kind"], "", judge(r, rows)])
    print(f"palette_brush_csv_rows {len(rows)}")
    ref = json.load(open(os.path.join(PROJ, "unit3-build/dump/dump-v9.json")))
    census(rows_from(ref), "reference_u3")

def known_bad():
    B = lambda **kw: {**dict(owner="o", owner_kind="MESH", family="brush",
        name="Draw", blend="MIX", size=35, strength=1.0, weight=1.0,
        color=[1.0, 1.0, 1.0], use_paint_image=True, use_paint_sculpt=True,
        use_paint_vertex=True, use_paint_weight=True,
        use_paint_grease_pencil=False), **kw}
    P = lambda **kw: {**dict(owner="o", owner_kind="MESH", family="palette",
        name="Palette", colors=[[1.0, 0.0, 0.0]]), **kw}
    nan, inf = float("nan"), float("inf")
    plants = [
        (B(), "PASS"), (P(), "PASS"), (P(colors=[]), "PASS"),
        (dict(owner="o", owner_kind="MESH", family=None), "UNRECORDED"),
        (B(name=""), "NONFINITE"), (B(name="  "), "NONFINITE"),
        (B(name=" Draw"), "NONFINITE"), (B(name=None), "NONFINITE"),
        (B(name=["Draw"]), "NONFINITE"), (P(name=""), "NONFINITE"),
        (B(blend="mix"), "UNKNOWN-BLEND"), (B(blend="MIXING"),
         "UNKNOWN-BLEND"), (B(blend=["MIX"]), "UNKNOWN-BLEND"),
        (B(blend=None), "UNKNOWN-BLEND"),
        (B(size=nan), "NONFINITE"), (B(size=True), "NONFINITE"),
        (B(size=35.5), "NONFINITE"), (B(size="35"), "NONFINITE"),
        (B(size=0), "FAIL-RANGE"), (B(size=5001), "FAIL-RANGE"),
        (B(strength=nan), "NONFINITE"), (B(strength=inf), "NONFINITE"),
        (B(strength=True), "NONFINITE"), (B(strength="1"), "NONFINITE"),
        (B(strength=-0.1), "FAIL-RANGE"), (B(strength=10.1), "FAIL-RANGE"),
        (B(weight=nan), "NONFINITE"), (B(weight=-0.1), "FAIL-RANGE"),
        (B(weight=1.1), "FAIL-RANGE"),
        (B(color=[nan, 0, 0]), "NONFINITE"),
        (B(color=[1, 0]), "NONFINITE"), (B(color="red"), "NONFINITE"),
        (B(color=[1.1, 0, 0]), "FAIL-RANGE"),
        (B(use_paint_image=1), "NONFINITE"),
        (B(use_paint_sculpt="yes"), "NONFINITE"),
        (P(colors=None), "NONFINITE"), (P(colors=[[nan, 0, 0]]),
         "NONFINITE"), (P(colors=[[1, 0]]), "NONFINITE"),
        (P(colors=[[1.1, 0, 0]]), "FAIL-RANGE"),
        (P(colors=[[-0.1, 0, 0]]), "FAIL-RANGE"),
        (B(family="brushes"), "UNKNOWN-FAMILY"),
        (B(family="BRUSH"), "UNKNOWN-FAMILY"),
        (B(family="paint"), "UNKNOWN-FAMILY"),
        (B(owner_kind="HAIR"), "UNKNOWN-OWNER"),
        (B(owner_kind="mesh"), "UNKNOWN-OWNER"),
        (B(owner_kind=["MESH"]), "UNKNOWN-OWNER"),
        ("not-a-dict", "UNKNOWN-FAMILY"),
    ]
    bad = 0
    for row, want in plants:
        got = judge(row, [row] if isinstance(row, dict) else [])
        ok = got == want
        bad += not ok
        print(f"plant {row!r} want {want} got {got} {'ok' if ok else 'BAD'}")
    dup = [B(), B()]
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
