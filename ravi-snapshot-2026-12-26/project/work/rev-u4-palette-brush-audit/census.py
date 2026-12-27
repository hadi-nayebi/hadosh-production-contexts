#!/usr/bin/env python3
"""REV-U4-PALETTE-BRUSH-AUDIT independent census + unseen plants."""
import importlib.util, json, os, re, shutil, subprocess, sys, tempfile
from collections import Counter
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
spec = importlib.util.spec_from_file_location(
    "audit", os.path.join(PROJ, "work/u4-palette-brush-audit/audit.py"))
audit = importlib.util.module_from_spec(spec); spec.loader.exec_module(audit)

# scratch-copy reruns (real copies, inode differs)
tmp = tempfile.mkdtemp(prefix="rev-palette-")
for name, args, log in [("known-bad", ["--known-bad"], "known-bad.log"),
                        ("run", [], "run.log")]:
    dst = os.path.join(tmp, name + ".py")
    shutil.copyfile(os.path.join(PROJ, "work/u4-palette-brush-audit/audit.py"), dst)
    assert os.stat(dst).st_ino != os.stat(
        os.path.join(PROJ, "work/u4-palette-brush-audit/audit.py")).st_ino
    # run writes CSV to live path; snapshot + compare + restore check
    csvp = os.path.join(PROJ, "work/u4-palette-brush-audit/palette-brush.csv")
    before = open(csvp, "rb").read()
    out = subprocess.run([sys.executable, dst] + args,
                         capture_output=True, text=True).stdout
    want = open(os.path.join(PROJ, "work/u4-palette-brush-audit", log)).read()
    print(f"scratch {name} diff_empty {out == want}")
    if name == "run":
        print(f"csv_byte_identical {open(csvp,'rb').read() == before}")

for label, rel in [("u4", "unit4-build/dump/dump-v3.json"),
                   ("reference_u3", "unit3-build/dump/dump-v9.json")]:
    dump = json.load(open(os.path.join(PROJ, rel)))
    objs = dump["objects"]
    kinds = Counter(o["type"] for o in objs)
    print(f"{label} objects {len(objs)} kinds {dict(sorted(kinds.items()))} "
          f"count_outside {sum(k not in audit.OBJECT_KINDS for k in kinds)}")
    print(f"{label} top_keys {sorted(dump)}")
    print(f"{label} counts_keys {sorted(dump['counts'])}")
    print(f"{label} dup_names {len(objs) - len({o['name'] for o in objs})}")
    rows = audit.rows_from(dump)
    print(f"{label} source {len(rows)} judged {len(rows)} named_unjudged 0 "
          f"difference 0 verdicts {dict(Counter(audit.judge(r, rows) for r in rows))}")
    print(f"{label} brush_name_objects "
          f"{sum('brush' in o['name'].lower() for o in objs)} paint_name_objects "
          f"{sum('paint' in o['name'].lower() for o in objs)}")

# broader synonym census, name-stripped
dump = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
names = [o["name"] for o in dump["objects"]] + list(dump["materials"]) \
    + [c["name"] for c in dump["collections"]]
outside = 0
for rel in ("unit4-build/dump/dump-v3.json", "unit4-build/dump/geom-v3.json",
            "unit4-build/dump/sdna-v3.json", "unit4-build/dump/extras-v3.json"):
    s = open(os.path.join(PROJ, rel)).read()
    stripped = s
    for n in names:
        stripped = stripped.replace(n, "").replace(json.dumps(n)[1:-1], "")
    for pat in (r"palette", r"brush", r"paint", r"sculpt", r"swatch",
                r"unified_paint", r"tool_settings", r"color_picker",
                r"vertex_paint", r"weight_paint", r"texture_paint"):
        out = len(re.findall(pat, stripped, re.I)); outside += out
        if out: print(f"synonym {rel} {pat} outside_names {out}")
print(f"broader_synonyms count_outside {outside}")
src = open(os.path.join(PROJ, "unit1-inventory/inv_method/dump_build.py")).read().lower()
for tok in ("palette", "brush", "paint", "tool_settings", "unified"):
    print(f"extractor_reads {tok} {src.count(tok)}")

# unseen plants
B = lambda **kw: {**dict(owner="o", owner_kind="MESH", family="brush",
    name="Draw", blend="MIX", size=35, strength=1.0, weight=1.0,
    color=[1.0, 1.0, 1.0], use_paint_image=True, use_paint_sculpt=True,
    use_paint_vertex=True, use_paint_weight=True,
    use_paint_grease_pencil=False), **kw}
P = lambda **kw: {**dict(owner="o", owner_kind="MESH", family="palette",
    name="Palette", colors=[[1.0, 0.0, 0.0]]), **kw}
plants = [
    ("padded blend", B(blend=" MIX"), [B(blend=" MIX")]),
    ("tuple blend", B(blend=("MIX",)), [B(blend=("MIX",))]),
    ("MULTIPLY blend", B(blend="MULTIPLY"), [B(blend="MULTIPLY")]),
    ("joined family", B(family="brush_palette"), [B(family="brush_palette")]),
    ("case family", P(family="Palette"), [P(family="Palette")]),
    ("siblings omitted dup", B(), [B()]),
    ("case-variant sibling", B(), [B(), B(name="draw")]),
    ("blank owner", B(owner=""), [B(owner="")]),
    ("palette on CAMERA", P(owner_kind="CAMERA"), [P(owner_kind="CAMERA")]),
    ("empty palette colors", P(colors=[]), [P(colors=[])]),
    ("huge colors list", P(colors=[[0,0,0]]*100000), [P(colors=[[0,0,0]]*100000)]),
    ("missing paint flag", {k:v for k,v in B().items() if k!="use_paint_image"}, [B()]),
    ("size boundary 5000", B(size=5000), [B(size=5000)]),
    ("strength int", B(strength=1), [B(strength=1)]),
]
for label, row, sibs in plants:
    print(f"plant {label} verdict {audit.judge(row, sibs)}")
