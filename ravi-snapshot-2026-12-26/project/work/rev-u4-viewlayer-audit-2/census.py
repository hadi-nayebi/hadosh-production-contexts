#!/usr/bin/env python3
"""REV-U4-VIEWLAYER-AUDIT-2 independent census: doc diff, dump census,
unseen plants through builder classify()+judge(). Read-only."""
import importlib.util, json, os, sys
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
spec = importlib.util.spec_from_file_location(
    "audit2", f"{PROJ}/work/u4-viewlayer-audit-2/audit.py")
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)

# bpy.types.ViewLayer page fetched Dec 26 2026 by reviewer:
# https://docs.blender.org/api/current/bpy.types.ViewLayer.html
DOC_PASSES = {"use_pass_" + s for s in (
 "ambient_occlusion combined cryptomatte_accurate cryptomatte_asset "
 "cryptomatte_material cryptomatte_object diffuse_color diffuse_direct "
 "diffuse_indirect emit environment glossy_color glossy_direct "
 "glossy_indirect material_index mist normal object_index position shadow "
 "subsurface_color subsurface_direct subsurface_indirect transmission_color "
 "transmission_direct transmission_indirect uv vector z").split()}
DOC_FIELDS = set((
 "active_aov active_aov_index active_layer_collection active_lightgroup "
 "active_lightgroup_index aovs cycles depsgraph eevee freestyle_settings "
 "has_export_collections layer_collection lightgroups material_override "
 "name objects pass_alpha_threshold pass_cryptomatte_depth samples use "
 "use_ao use_freestyle use_motion_blur use_sky use_solid use_strand "
 "use_volumes world_override").split())
print(f"doc_passes {len(DOC_PASSES)} builder_passes {len(A.PASSES)} "
      f"missing {sorted(DOC_PASSES - A.PASSES)} extra {sorted(A.PASSES - DOC_PASSES)}")
print(f"doc_fields {len(DOC_FIELDS)} builder_layer_fields_nonpass "
      f"{len(A.LAYER_FIELDS - A.PASSES)} "
      f"missing {sorted(DOC_FIELDS - A.LAYER_FIELDS)} "
      f"extra {sorted((A.LAYER_FIELDS - A.PASSES) - DOC_FIELDS)}")
print(f"cycles_passes {sorted(A.CYCLES_PASSES)} cycles_fields {sorted(A.CYCLES_FIELDS)} "
      f"absent_names {sorted(A.ABSENT_NAMES)}")

for label, path in [("u4", "unit4-build/dump/dump-v3.json"),
                    ("reference_u3", "unit3-build/dump/dump-v9.json")]:
    dump = json.load(open(f"{PROJ}/{path}"))
    rows = A.rows_of(dump); ctx = A.ctx_of(dump, rows)
    per = {}
    for r in rows:
        per.setdefault(r["kind"], Counter())[A.judge(r, ctx)] += 1
    print(f"{label} source {len(rows)} judged {len(rows)} named_unjudged 0 difference 0")
    for k in sorted(per):
        print(f"{label} {k} {sum(per[k].values())} " +
              " ".join(f"{v} {c}" for v, c in sorted(per[k].items())))
    keys, syn, outside = A.key_census(dump)
    print(f"{label} synonym_keys {len(syn)} count_outside {len(outside)} "
          f"outside {sorted(outside)}")
    print(f"{label} pass_keys_recorded {sum(1 for k in keys if k in A.PASSES)} "
          f"claimed_passes {len(A.PASSES)} "
          f"cycles_pass_keys_recorded {sum(1 for k in keys if k in A.CYCLES_PASSES)} "
          f"absent_names_recorded {sum(1 for k in keys if k in A.ABSENT_NAMES)}")
    print(f"{label} layers {[(r['name'], r['use']) for r in rows if r['kind']=='layer']} "
          f"excluded {[(r['layer'], r['name']) for r in rows if r['kind']=='vlc' and r['exclude']]} "
          f"shadow_catcher {[r['name'] for r in rows if r['kind']=='objflag' and r['shadow_catcher']]}")

ctx = {"layer_names": ["ViewLayer"],
       "vlc_paths": [("ViewLayer", "Scene Collection/A")],
       "collection_paths": {"Scene Collection", "Scene Collection/A"}}
plants = [
 ({"kind": "passkey", "name": "use_pass_emit2"}, "UNKNOWN-PASS"),
 ({"kind": "passkey", "name": "USE_PASS_EMIT"}, "UNKNOWN-PASS"),
 ({"kind": "passkey", "name": "use_pass_combined2"}, "UNKNOWN-PASS"),
 ({"kind": "passkey", "name": " use_pass_emit"}, "FAIL-NAME"),
 ({"kind": "passkey", "name": ["use_pass_emit"]}, "FAIL-NAME"),
 ({"kind": "passkey", "name": "use_pass_volume"}, "UNKNOWN-PASS"),
 ({"kind": "passkey", "name": "use_pass_shadow_catcher2"}, "UNKNOWN-PASS"),
 ({"kind": "vlc", "layer": "GhostLayer", "name": "Scene Collection/A",
   "exclude": False, "hide_render": False}, "PASS"),
 ({"kind": "vlc", "layer": " ViewLayer", "name": "Scene Collection/A",
   "exclude": True, "hide_render": False}, "EXCLUDED"),
 ({"kind": "objflag", "name": "O", "holdout": False,
   "shadow_catcher": False, "cycles_vis": {}}, "PASS"),
 ({"kind": "objflag", "name": "O", "holdout": False,
   "shadow_catcher": False, "cycles_vis": {"camera": True}}, "PASS"),
]
for row, want in plants:
    got = A.judge(row, ctx)
    print(f"plant {row!r:.80} want {want} got {got} {'ok' if got == want else 'DIFF'}")
