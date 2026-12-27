#!/usr/bin/env python3
"""REV-U4-VIEWLAYER-AUDIT independent census + unseen plants.
Re-derives counts from the dumps directly (not via builder rows),
reruns builder from a scratch copy, plants spellings the builder
did not contain through classify()+judge()."""
import json, os, re, shutil, subprocess, sys
from collections import Counter
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, f"{PROJ}/work/u4-viewlayer-audit")
import audit as A

# Blender 4.x bpy.types.ViewLayer use_pass_* (docs.blender.org/api/current/
# bpy.types.ViewLayer.html, fetched Dec 26 2026): 29 flags.
DOC_PASSES = {"use_pass_ambient_occlusion","use_pass_combined",
 "use_pass_cryptomatte_accurate","use_pass_cryptomatte_asset",
 "use_pass_cryptomatte_material","use_pass_cryptomatte_object",
 "use_pass_diffuse_color","use_pass_diffuse_direct","use_pass_diffuse_indirect",
 "use_pass_emit","use_pass_environment","use_pass_glossy_color",
 "use_pass_glossy_direct","use_pass_glossy_indirect","use_pass_material_index",
 "use_pass_mist","use_pass_normal","use_pass_object_index","use_pass_position",
 "use_pass_shadow","use_pass_subsurface_color","use_pass_subsurface_direct",
 "use_pass_subsurface_indirect","use_pass_transmission_color",
 "use_pass_transmission_direct","use_pass_transmission_indirect",
 "use_pass_uv","use_pass_vector","use_pass_z"}
print(f"doc_passes {len(DOC_PASSES)} builder_passes {len(A.PASSES)}")
print(f"in_doc_not_builder {sorted(DOC_PASSES - A.PASSES)}")
print(f"in_builder_not_doc {sorted(A.PASSES - DOC_PASSES)}")

for label, path in [("u4", "unit4-build/dump/dump-v3.json"),
                    ("reference_u3", "unit3-build/dump/dump-v9.json")]:
    d = json.load(open(f"{PROJ}/{path}")); sc = d["scene"]
    layers = sc.get("view_layers") or []
    vlc = sc.get("view_layer_collections") or {}
    post = sc.get("render_post") or {}
    objs = d["objects"]
    excl = [(ln, r[0]) for ln, tree in vlc.items() for r in tree if r[1]]
    hid = [(ln, r[0]) for ln, tree in vlc.items() for r in tree if r[2]]
    sc_names = [o["name"] for o in objs if o.get("shadow_catcher")]
    hold = [o["name"] for o in objs if o.get("holdout")]
    vis_keys = Counter(k for o in objs for k in (o.get("cycles_vis") or {}))
    total = len(layers) + sum(len(t) for t in vlc.values()) + len(post) + len(objs)
    print(f"{label} layers {len(layers)} {layers} vlc_rows "
          f"{sum(len(t) for t in vlc.values())} post {sorted(post)} "
          f"objs {len(objs)} total {total}")
    print(f"{label} excluded {len(excl)} {excl} hidden {len(hid)} "
          f"shadow_catcher {len(sc_names)} {sc_names} holdout {len(hold)}")
    print(f"{label} cycles_vis_keys {dict(sorted(vis_keys.items()))}")
    keys = Counter()
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items(): keys[k] += 1; walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(d)
    syn = {k for k in keys if A.SYN.search(k)}
    claimed = A.PASSES | A.LAYER_FIELDS | A.LC_FIELDS | A.POST | {
        "view_layers","view_layer_collections","holdout","shadow_catcher",
        "layer","denoise","use_denoising"}
    print(f"{label} synonym_keys {len(syn)} count_outside {len(syn-claimed)} "
          f"outside {sorted(syn-claimed)}")
    print(f"{label} pass_keys_recorded_builder {sum(1 for k in keys if k in A.PASSES)} "
          f"pass_keys_recorded_doc {sum(1 for k in keys if k in DOC_PASSES)}")

gen = json.load(open(f"{PROJ}/unit3-build/spec/render.json"))
print(f"gen_spec compositor {gen['compositor']} view_layers {gen['view_layers']}")

# scratch rerun of builder, diff vs stored logs + csv byte-identical
scr = f"{PROJ}/work/rev-u4-viewlayer-audit/scratch"
shutil.copyfile(f"{PROJ}/work/u4-viewlayer-audit/audit.py", f"{scr}/audit.py")
for args, stored in [(["--known-bad"], "known-bad.log"), ([], "run.log")]:
    out = subprocess.run([sys.executable, f"{scr}/audit.py"] + args,
                         capture_output=True, text=True)
    want = open(f"{PROJ}/work/u4-viewlayer-audit/{stored}").read()
    print(f"rerun {stored} rc {out.returncode} diff_empty {out.stdout == want}")
print("csv_byte_identical",
      open(f"{scr}/layers.csv","rb").read() ==
      open(f"{PROJ}/work/u4-viewlayer-audit/layers.csv","rb").read())

# unseen plants (not in builder's 37) through classify+judge
ctx = {"layer_names": ["ViewLayer"], "vlc_paths": [],
       "collection_paths": {"Scene Collection", "Scene Collection/A"}}
plants = [
 ({"kind":"passkey","name":"use_pass_emit"}, "real Blender flag"),
 ({"kind":"passkey","name":"use_pass_subsurface_direct"}, "real Blender flag"),
 ({"kind":"passkey","name":"use_pass_cryptomatte_accurate"}, "real Blender flag"),
 ({"kind":"passkey","name":"use_pass_emission"}, "no such ViewLayer attr"),
 ({"kind":"passkey","name":"use_pass_volume_direct"}, "Cycles settings, not ViewLayer"),
 ({"kind":"passkey","name":"use_pass_bloom"}, "Eevee, removed 4.2"),
 ({"kind":"passkey","name":"use_pass_z "}, "trailing space"),
 ({"kind":"passkey","name":"use_pass_combined"}, "real, builder unplanted"),
 ({"kind":"layer","name":" ViewLayer","use":True}, "padded name"),
 ({"kind":"objflag","name":"O","holdout":False,"shadow_catcher":False}, "cycles_vis missing"),
 ({"kind":"objflag","name":"O","holdout":False,"shadow_catcher":False,
   "cycles_vis":{"diffuse":False,"scatter":False}}, "vis keys extractor never records"),
 ({"kind":"vlc","name":"Scene Collection/A","exclude":False,"hide_render":False}, "layer key missing"),
 ({"kind":"post","name":"use_compositing","value":True}, "clean post"),
]
for row, note in plants:
    print(f"plant {row['name']!r} kind {row['kind']} verdict {A.judge(row, ctx)} ({note})")
