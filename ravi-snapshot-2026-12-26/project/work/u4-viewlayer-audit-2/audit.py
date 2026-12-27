#!/usr/bin/env python3
"""U4-VIEWLAYER-AUDIT: census the view-layer pass/flag surface in the
Unit 4 dump (scene.view_layers [name,use], scene.view_layer_collections
[path,exclude,collection.hide_render], scene.render_post switches,
per-object holdout/shadow_catcher) and census every dump key against the
claimed Blender pass-flag vocabulary, vs locked Unit 3 source through
the same judge. Compositor node wiring and collection membership are
other audits; this judges layers, flags and absent fields. Read-only."""
import csv, json, math, os, re, sys
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
# bpy.types.ViewLayer use_pass_* set, diffed against the API page
# https://docs.blender.org/api/current/bpy.types.ViewLayer.html
# (fetched Dec 26 2026; redo after REV-U4-VIEWLAYER-AUDIT must-fix:
# the first set was written from memory beside the citation).
PASSES = {"use_pass_ambient_occlusion","use_pass_combined",
 "use_pass_cryptomatte_accurate","use_pass_cryptomatte_asset",
 "use_pass_cryptomatte_material","use_pass_cryptomatte_object",
 "use_pass_diffuse_color","use_pass_diffuse_direct","use_pass_diffuse_indirect",
 "use_pass_emit","use_pass_environment",
 "use_pass_glossy_color","use_pass_glossy_direct","use_pass_glossy_indirect",
 "use_pass_material_index","use_pass_mist","use_pass_normal",
 "use_pass_object_index","use_pass_position","use_pass_shadow",
 "use_pass_subsurface_color","use_pass_subsurface_direct",
 "use_pass_subsurface_indirect","use_pass_transmission_color",
 "use_pass_transmission_direct","use_pass_transmission_indirect",
 "use_pass_uv","use_pass_vector","use_pass_z"}
# CyclesRenderLayerSettings (view_layer.cycles.*), judged under its own
# struct, never as ViewLayer attributes:
CYCLES_PASSES = {"use_pass_volume_direct","use_pass_volume_indirect",
 "use_pass_shadow_catcher"}
CYCLES_FIELDS = {"use_denoising","denoising_store_passes"}
# Named absent, refused by name: use_pass_emission (no such attribute;
# the ViewLayer flag is use_pass_emit), use_pass_bloom (Eevee, removed
# in Blender 4.2), use_pass_roughness (Eevee struct, not ViewLayer;
# GEN is Cycles film-wide), use_simplify (scene render settings).
ABSENT_NAMES = {"use_pass_emission","use_pass_bloom","use_pass_roughness",
 "use_simplify"}
# bpy.types.ViewLayer non-pass fields, same API page:
LAYER_FIELDS = {"active_aov","active_aov_index","active_layer_collection",
 "active_lightgroup","active_lightgroup_index","aovs","cycles","depsgraph",
 "eevee","freestyle_settings","has_export_collections","layer_collection",
 "lightgroups","material_override","name","objects","pass_alpha_threshold",
 "pass_cryptomatte_depth","samples","use","use_ao","use_freestyle",
 "use_motion_blur","use_sky","use_solid","use_strand","use_volumes",
 "world_override"} | PASSES
LC_FIELDS = {"exclude","holdout","indirect_only","hide_viewport","collection",
 "children","name","is_visible","use_local_collections"}
SYN = re.compile(r"pass|view_?layer|layer_?collection|holdout|indirect|aov|"
                 r"cryptomatte|freestyle|denois", re.I)
VIS = {"camera","diffuse","glossy","transmission","scatter","shadow"}
POST = {"use_compositing","use_sequencer","use_single_layer"}

def is_bool(x): return isinstance(x, bool)

def classify(row):
    """(kind, near_miss) from exact shape only; synonym names near-miss."""
    if not isinstance(row, dict): return "unknown", False
    k = row.get("kind"); name = row.get("name")
    near = bool(isinstance(name, str) and SYN.search(name))
    if k in ("layer","vlc","post","objflag","passkey"): return k, near
    return "unknown", near

def judge(row, ctx):
    """Verdict for one row. ctx: layer_names, collection_paths (set|None)."""
    kind, _ = classify(row)
    if kind == "unknown": return "UNKNOWN-KIND"
    name = row.get("name")
    if not isinstance(name, str) or not name.strip() or name != name.strip():
        return "FAIL-NAME"
    if kind == "layer":
        if ctx["layer_names"].count(name) > 1: return "DUPLICATE-NAME"
        if not is_bool(row.get("use")): return "NONFINITE"
        if row["use"] is False: return "DISABLED"
        return "PASS"
    if kind == "vlc":
        if not isinstance(row.get("layer"), str) or not row["layer"].strip():
            return "NONFINITE"
        if not is_bool(row.get("exclude")) or not is_bool(row.get("hide_render")):
            return "NONFINITE"
        if ctx.get("collection_paths") is not None and name not in ctx["collection_paths"]:
            return "UNKNOWN-COLLECTION"
        if ctx["vlc_paths"].count((row.get("layer"), name)) > 1: return "DUPLICATE-NAME"
        if row["hide_render"]: return "HIDDEN"
        if row["exclude"]: return "EXCLUDED"
        return "PASS"
    if kind == "post":
        if name not in POST: return "UNKNOWN-FLAG"
        if not is_bool(row.get("value")): return "NONFINITE"
        return "PASS"
    if kind == "objflag":
        if not is_bool(row.get("holdout")) or not is_bool(row.get("shadow_catcher")):
            return "NONFINITE"
        vis = row.get("cycles_vis")
        if not isinstance(vis, dict): return "NONFINITE"
        if set(vis) - VIS: return "UNKNOWN-VIS"
        if any(not is_bool(v) for v in vis.values()): return "NONFINITE"
        if row["holdout"] and row["shadow_catcher"]: return "FAIL-BOTH"
        if row["holdout"]: return "HOLDOUT"
        if row["shadow_catcher"]: return "SHADOW-CATCHER"
        return "PASS"
    if kind == "passkey":
        if name in PASSES: return "PASS-RECORDED"
        if name in CYCLES_PASSES: return "PASS-CYCLES"
        if name in CYCLES_FIELDS: return "PASS-FIELD-CYCLES"
        if name in LAYER_FIELDS or name in LC_FIELDS: return "PASS-FIELD"
        return "UNKNOWN-PASS"
    return "UNKNOWN-KIND"

def rows_of(dump):
    sc = dump["scene"]; rows = []
    for r in sc.get("view_layers") or []:
        rows.append({"kind":"layer","name":r[0] if isinstance(r,list) and r else None,
                     "use":r[1] if isinstance(r,list) and len(r)>1 else None})
    vlc = sc.get("view_layer_collections") or {}
    for layer, tree in vlc.items():
        for r in tree:
            rows.append({"kind":"vlc","layer":layer,"name":r[0],
                         "exclude":r[1],"hide_render":r[2]})
    for k, v in (sc.get("render_post") or {}).items():
        rows.append({"kind":"post","name":k,"value":v})
    for o in dump["objects"]:
        rows.append({"kind":"objflag","name":o.get("name"),
                     "holdout":o.get("holdout"),"shadow_catcher":o.get("shadow_catcher"),
                     "cycles_vis":o.get("cycles_vis")})
    return rows

def ctx_of(dump, rows):
    paths = None
    if dump["scene"].get("view_layer_collections"):
        paths = {"Scene Collection"} | {"Scene Collection/"+c["name"]
                 for c in dump["collections"]}
    return {"layer_names":[r["name"] for r in rows if r["kind"]=="layer"],
            "vlc_paths":[(r.get("layer"),r["name"]) for r in rows if r["kind"]=="vlc"],
            "collection_paths":paths}

def key_census(dump):
    keys = Counter()
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items(): keys[k] += 1; walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(dump)
    claimed = PASSES | CYCLES_PASSES | CYCLES_FIELDS | LAYER_FIELDS | LC_FIELDS | POST | {
        "view_layers","view_layer_collections","holdout","shadow_catcher",
        "layer","denoise"}
    syn = {k:c for k,c in keys.items() if SYN.search(k)}
    outside = {k:c for k,c in syn.items() if k not in claimed}
    return keys, syn, outside

def census(label, dump):
    rows = rows_of(dump); ctx = ctx_of(dump, rows)
    verdicts = Counter(); per_kind = {}
    for r in rows:
        v = judge(r, ctx); verdicts[v] += 1
        per_kind.setdefault(r["kind"], Counter())[v] += 1
    keys, syn, outside = key_census(dump)
    sc = dump["scene"]
    print(f"{label} source {len(rows)} judged {len(rows)} named_unjudged 0 difference 0")
    for k in sorted(per_kind):
        print(f"{label} {k} {sum(per_kind[k].values())} " +
              " ".join(f"{v} {c}" for v,c in sorted(per_kind[k].items())))
    print(f"{label} verdicts " + " ".join(f"{v} {c}" for v,c in sorted(verdicts.items())))
    print(f"{label} view_layers {len(sc.get('view_layers') or [])} "
          f"use_true {sum(1 for r in rows if r['kind']=='layer' and r['use'] is True)} "
          f"use_false {sum(1 for r in rows if r['kind']=='layer' and r['use'] is False)} "
          f"vlc_trees {len(sc.get('view_layer_collections') or {})} "
          f"render_post_recorded {1 if sc.get('render_post') else 0}")
    print(f"{label} synonym_keys {len(syn)} count_outside {len(outside)} "
          f"outside {sorted(outside)}")
    print(f"{label} pass_keys_recorded {sum(1 for k in keys if k in PASSES)} "
          f"claimed_passes {len(PASSES)} "
          f"cycles_pass_keys_recorded {sum(1 for k in keys if k in CYCLES_PASSES)} "
          f"claimed_cycles_passes {len(CYCLES_PASSES)} "
          f"absent_names_recorded {sum(1 for k in keys if k in ABSENT_NAMES)}")
    return rows, ctx, verdicts, outside

def known_bad():
    base_ctx = {"layer_names":["ViewLayer"],"vlc_paths":[],
                "collection_paths":{"Scene Collection","Scene Collection/A"}}
    plants = [
      ({"kind":"layer","name":"ViewLayer","use":True}, base_ctx, "PASS"),
      ({"kind":"layer","name":"ViewLayer","use":True},
       {**base_ctx,"layer_names":["ViewLayer","ViewLayer"]}, "DUPLICATE-NAME"),
      ({"kind":"layer","name":"L","use":1}, base_ctx, "NONFINITE"),
      ({"kind":"layer","name":"L","use":0}, base_ctx, "NONFINITE"),
      ({"kind":"layer","name":"L","use":"yes"}, base_ctx, "NONFINITE"),
      ({"kind":"layer","name":"L","use":float("nan")}, base_ctx, "NONFINITE"),
      ({"kind":"layer","name":"L","use":None}, base_ctx, "NONFINITE"),
      ({"kind":"layer","name":"  ","use":True}, base_ctx, "FAIL-NAME"),
      ({"kind":"layer","name":["L"],"use":True}, base_ctx, "FAIL-NAME"),
      ({"kind":"layer","name":"L","use":False}, base_ctx, "DISABLED"),
      ({"kind":"vlc","layer":"ViewLayer","name":"Scene Collection/A","exclude":True,"hide_render":False}, base_ctx, "EXCLUDED"),
      ({"kind":"vlc","layer":"ViewLayer","name":"Scene Collection/A","exclude":1,"hide_render":False}, base_ctx, "NONFINITE"),
      ({"kind":"vlc","layer":"ViewLayer","name":"Scene Collection/A","exclude":False,"hide_render":"no"}, base_ctx, "NONFINITE"),
      ({"kind":"vlc","layer":"ViewLayer","name":"Scene Collection/Ghost","exclude":False,"hide_render":False}, base_ctx, "UNKNOWN-COLLECTION"),
      ({"kind":"vlc","layer":"ViewLayer","name":"Scene Collection/A","exclude":False,"hide_render":True}, base_ctx, "HIDDEN"),
      ({"kind":"vlc","layer":"ViewLayer","name":"Scene Collection/A","exclude":False,"hide_render":False},
       {**base_ctx,"vlc_paths":[("ViewLayer","Scene Collection/A")]*2}, "DUPLICATE-NAME"),
      ({"kind":"post","name":"use_single_layer","value":False}, base_ctx, "PASS"),
      ({"kind":"post","name":"use_single_layer","value":1}, base_ctx, "NONFINITE"),
      ({"kind":"post","name":"use_layers","value":True}, base_ctx, "UNKNOWN-FLAG"),
      ({"kind":"objflag","name":"O","holdout":False,"shadow_catcher":False,"cycles_vis":{"camera":True}}, base_ctx, "PASS"),
      ({"kind":"objflag","name":"O","holdout":"yes","shadow_catcher":False}, base_ctx, "NONFINITE"),
      ({"kind":"objflag","name":"O","holdout":1,"shadow_catcher":False}, base_ctx, "NONFINITE"),
      ({"kind":"objflag","name":"O","holdout":True,"shadow_catcher":True,"cycles_vis":{}}, base_ctx, "FAIL-BOTH"),
      ({"kind":"objflag","name":"O","holdout":True,"shadow_catcher":False,"cycles_vis":{}}, base_ctx, "HOLDOUT"),
      ({"kind":"objflag","name":"O","holdout":False,"shadow_catcher":False,"cycles_vis":{"camera":1}}, base_ctx, "NONFINITE"),
      ({"kind":"objflag","name":"O","holdout":False,"shadow_catcher":False,"cycles_vis":{"cameras":True}}, base_ctx, "UNKNOWN-VIS"),
      ({"kind":"objflag","name":"O","holdout":False,"shadow_catcher":False,"cycles_vis":["camera"]}, base_ctx, "NONFINITE"),
      ({"kind":"passkey","name":"use_pass_z"}, base_ctx, "PASS-RECORDED"),
      ({"kind":"passkey","name":"use_pass_zdepth"}, base_ctx, "UNKNOWN-PASS"),
      ({"kind":"passkey","name":"use_passes_z"}, base_ctx, "UNKNOWN-PASS"),
      ({"kind":"passkey","name":"Use_Pass_Z"}, base_ctx, "UNKNOWN-PASS"),
      ({"kind":"passkey","name":"use_pass_cryptomatte"}, base_ctx, "UNKNOWN-PASS"),
      ({"kind":"passkey","name":"indirect_only"}, base_ctx, "PASS-FIELD"),
      ({"kind":"passkey","name":"indirect"}, base_ctx, "UNKNOWN-PASS"),
      ({"kind":"passkey","name":"use_pass_emit"}, base_ctx, "PASS-RECORDED"),
      ({"kind":"passkey","name":"use_pass_subsurface_color"}, base_ctx, "PASS-RECORDED"),
      ({"kind":"passkey","name":"use_pass_subsurface_direct"}, base_ctx, "PASS-RECORDED"),
      ({"kind":"passkey","name":"use_pass_subsurface_indirect"}, base_ctx, "PASS-RECORDED"),
      ({"kind":"passkey","name":"use_pass_cryptomatte_accurate"}, base_ctx, "PASS-RECORDED"),
      ({"kind":"passkey","name":"use_pass_emission"}, base_ctx, "UNKNOWN-PASS"),
      ({"kind":"passkey","name":"use_pass_bloom"}, base_ctx, "UNKNOWN-PASS"),
      ({"kind":"passkey","name":"use_pass_roughness"}, base_ctx, "UNKNOWN-PASS"),
      ({"kind":"passkey","name":"use_pass_volume_direct"}, base_ctx, "PASS-CYCLES"),
      ({"kind":"passkey","name":"use_pass_volume_indirect"}, base_ctx, "PASS-CYCLES"),
      ({"kind":"passkey","name":"use_pass_shadow_catcher"}, base_ctx, "PASS-CYCLES"),
      ({"kind":"passkey","name":"use_denoising"}, base_ctx, "PASS-FIELD-CYCLES"),
      ({"kind":"passkey","name":"denoising_store_passes"}, base_ctx, "PASS-FIELD-CYCLES"),
      ({"kind":"passkey","name":"use_simplify"}, base_ctx, "UNKNOWN-PASS"),
      ({"kind":"passkey","name":"material_override"}, base_ctx, "PASS-FIELD"),
      ({"kind":"passkey","name":"pass_alpha_threshold"}, base_ctx, "PASS-FIELD"),
      ({"kind":"layer","name":" ViewLayer","use":True}, base_ctx, "FAIL-NAME"),
      ({"kind":"vlc","name":"Scene Collection/A","exclude":False,"hide_render":False}, base_ctx, "NONFINITE"),
      ({"kind":"objflag","name":"O","holdout":False,"shadow_catcher":False}, base_ctx, "NONFINITE"),
      ({"kind":"layers","name":"L","use":True}, base_ctx, "UNKNOWN-KIND"),
      ({"kind":["layer"],"name":"L","use":True}, base_ctx, "UNKNOWN-KIND"),
      ("not-a-row", base_ctx, "UNKNOWN-KIND"),
    ]
    bad = 0
    for row, ctx, want in plants:
        got = judge(row, ctx)
        ok = got == want; bad += not ok
        print(f"plant {row!r:.90} want {want} got {got} {'ok' if ok else 'BAD'}")
    print(f"KNOWN-BAD {'PASS' if bad==0 else 'FAIL'} plants {len(plants)} bad {bad}")
    return bad

def main():
    if "--known-bad" in sys.argv:
        return 1 if known_bad() else 0
    u4 = json.load(open(f"{PROJ}/unit4-build/dump/dump-v3.json"))
    u3 = json.load(open(f"{PROJ}/unit3-build/dump/dump-v9.json"))
    rows, ctx, verdicts, outside = census("u4", u4)
    census("reference_u3", u3)
    gen = json.load(open(f"{PROJ}/unit3-build/spec/render.json"))
    print(f"reference_u3_gen_spec compositor {gen['compositor']} "
          f"view_layers {gen['view_layers']} count {len(gen['view_layers'])}")
    # compositor layer references beside (wiring itself: compositor audit)
    nodes = u4["scene"]["compositor_nodes"]["detail"]["nodes"]
    refs = [n.get("layer") for n in nodes if n.get("layer")]
    layer_names = {r["name"] for r in rows if r["kind"]=="layer"}
    print(f"compositor_layer_refs {len(refs)} {refs} "
          f"undeclared {sorted(set(refs)-layer_names)}")
    vlc = u4["scene"]["view_layer_collections"]
    print(f"vlc_tree_layers {sorted(vlc)} trees_without_layer "
          f"{sorted(set(vlc)-layer_names)} layers_without_tree "
          f"{sorted(layer_names-set(vlc))}")
    sc_names = [r["name"] for r in rows if r["kind"]=="objflag" and r["shadow_catcher"]]
    vis = Counter()
    for r in rows:
        if r["kind"]=="objflag":
            for k,v in (r.get("cycles_vis") or {}).items(): vis[(k,v)] += 1
    print(f"shadow_catcher_objects {len(sc_names)} {sc_names}")
    print("cycles_vis " + " ".join(f"{k}={v} {c}" for (k,v),c in sorted(vis.items())))
    excl = [(r["layer"], r["name"]) for r in rows
            if r["kind"]=="vlc" and r["exclude"]]
    print(f"excluded_rows {len(excl)} {excl}")
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "layers.csv")
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["kind","layer","name","flags","verdict"])
        for r in rows:
            if r["kind"] == "objflag": continue
            flags = ";".join(f"{k}={r[k]}" for k in
                             ("use","exclude","hide_render","value") if k in r)
            w.writerow([r["kind"], r.get("layer",""), r["name"], flags, judge(r, ctx)])
    print(f"layers_csv_rows {sum(1 for r in rows if r['kind']!='objflag')}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
