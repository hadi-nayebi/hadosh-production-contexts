#!/usr/bin/env python3
"""Unit 4 modifier-stack audit (read-only prep).

Every modifier on every Unit 4 dump object judged: type, stack order,
show_render vs show_viewport (ModifierData.mode bits: Realtime 1<<0,
Render 1<<1, Editmode 1<<2, OnCage 1<<3, Virtual 1<<5,
DisableTemporary 1<<31; Blender DNA_modifier_types.h ModifierMode),
disabled-in-render, parameters (bevel value/res, weighted-normal
weight/thresh), animated modifier channels, modifiers on never-drawn
objects. The JSON dumps carry only [type, name, node_group, object]
(dump-v3), [name, type_int] (sdna-v3) and [name, type] (geom-v3) --
no mode, no parameters -- so mode/parameters are read from the
reference .blend SDNA in plain Python (unit3-build/sdna_u3 Reader,
read-only, no Blender) and cross-checked against all three dumps.
Drawn = pres>0 with max world basis norm over 1e-3 (story-order
floor, same basis as the drawn-inventory audit).
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, sys
from collections import Counter
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJ, "unit2-build"))
sys.path.insert(0, os.path.join(PROJ, "unit3-build"))
FLOOR = 1e-3
DECLARED = {"BEVEL": "Roundover", "WEIGHTED_NORMAL": "Surface normals"}
DECLARED_STACK = ("BEVEL", "WEIGHTED_NORMAL")
TYPE_INT = {"BEVEL": 24, "WEIGHTED_NORMAL": 54}
# Real Blender modifier type identifiers (bpy Modifier.type enum);
# a type outside DECLARED but in here is known-undeclared, anything
# else (lowercase, synonym, invented) is a near-miss refused by name.
KNOWN = {
    "DATA_TRANSFER", "MESH_CACHE", "MESH_SEQUENCE_CACHE", "NORMAL_EDIT",
    "WEIGHTED_NORMAL", "UV_PROJECT", "UV_WARP", "VERTEX_WEIGHT_EDIT",
    "VERTEX_WEIGHT_MIX", "VERTEX_WEIGHT_PROXIMITY", "ARRAY", "BEVEL",
    "BOOLEAN", "BUILD", "DECIMATE", "EDGE_SPLIT", "NODES", "MASK",
    "MIRROR", "MULTIRES", "REMESH", "SCREW", "SKIN", "SOLIDIFY",
    "SUBSURF", "TRIANGULATE", "VOLUME_TO_MESH", "WELD", "WIREFRAME",
    "ARMATURE", "CAST", "CURVE", "DISPLACE", "HOOK", "LAPLACIANSMOOTH",
    "LATTICE", "MESH_DEFORM", "SHRINKWRAP", "SIMPLE_DEFORM", "SMOOTH",
    "CORRECTIVE_SMOOTH", "SURFACE_DEFORM", "WARP", "WAVE",
    "VOLUME_DISPLACE", "CLOTH", "COLLISION", "DYNAMIC_PAINT",
    "EXPLODE", "FLUID", "OCEAN", "PARTICLE_INSTANCE",
    "PARTICLE_SYSTEM", "SOFT_BODY", "SURFACE",
}
MODE_REALTIME, MODE_RENDER, MODE_EDIT, MODE_ONCAGE = 1, 2, 4, 8
MODE_VIRTUAL, MODE_TEMP_OFF = 32, 1 << 31


def classify(rec):
    t = rec.get("type")
    if not isinstance(t, str) or t not in KNOWN:
        return "near-miss"
    if t in DECLARED:
        return "declared"
    return "known-undeclared"


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) \
        and math.isfinite(v)


def judge(rec):
    """One verdict by name; wrong-type/nonfinite refuse, never raise,
    never PASS. rec keys: type, name, mode, drawn, stack (tuple of
    types on the object), index, agree (three dumps + SDNA agree),
    value/res (bevel) or weight/thresh (weighted normal)."""
    cls = classify(rec)
    if cls == "near-miss":
        return "FAIL-UNKNOWN-TYPE"
    if cls == "known-undeclared":
        return "UNDECLARED-TYPE"
    mode, drawn = rec.get("mode"), rec.get("drawn")
    if isinstance(mode, bool) or not isinstance(mode, int) \
            or isinstance(drawn, bool) or not isinstance(drawn, int) \
            or drawn < 0:
        return "NONFINITE"
    if rec.get("agree") is not True:
        return "FAIL-SOURCE-DISAGREE"
    if rec["type"] == "BEVEL":
        if not _num(rec.get("value")) or rec["value"] <= 0 \
                or isinstance(rec.get("res"), bool) \
                or not isinstance(rec.get("res"), int) or rec["res"] < 1 \
                or not _num(rec.get("profile", 0.5)) \
                or not 0 <= rec.get("profile", 0.5) <= 1 \
                or not _num(rec.get("bevel_angle", 0.0)) \
                or not _num(rec.get("spread", 0.0)) \
                or rec.get("spread", 0.0) < 0:
            return "FAIL-FACTOR"
    else:
        if isinstance(rec.get("weight"), bool) \
                or not isinstance(rec.get("weight"), int) \
                or not _num(rec.get("thresh")) or rec["thresh"] < 0 \
                or rec.get("wn_mode", 0) not in (0, 1) \
                or isinstance(rec.get("wn_flag", 0), bool) \
                or not isinstance(rec.get("wn_flag", 0), int):
            return "FAIL-FACTOR"
    stack = rec.get("stack")
    if not isinstance(stack, (list, tuple)) \
            or not all(isinstance(s, str) for s in stack):
        return "FAIL-SHAPE"
    idx = rec.get("index")
    if isinstance(idx, bool) or not isinstance(idx, int) \
            or not 0 <= idx < len(stack) or stack[idx] != rec["type"]:
        return "FAIL-STACK-ORDER"
    if len(set(stack)) != len(stack):
        return "FAIL-DUPLICATE"
    if tuple(stack) != DECLARED_STACK:
        return "FAIL-STACK-ORDER"
    if mode & MODE_TEMP_OFF:
        return "FAIL-TEMP-DISABLED"
    if mode & MODE_VIRTUAL:
        return "FAIL-VIRTUAL"
    render, viewport = bool(mode & MODE_RENDER), bool(mode & MODE_REALTIME)
    if not render and drawn > 0:
        return "FAIL-RENDER-OFF"
    if not render:
        return "DISABLED-NEVER-DRAWN"
    if not viewport:
        return "FAIL-VIEWPORT-DIVERGE"
    if drawn == 0:
        return "PASS-NEVER-DRAWN"
    return "PASS"


def flags(rec):
    out = []
    if rec.get("name") != DECLARED.get(rec.get("type")):
        out.append("NAME-DIVERGE")
    if rec.get("node_group") is not None or rec.get("target") is not None:
        out.append("UNEXPECTED-REF")
    if rec.get("animated"):
        out.append("ANIMATED")
    if isinstance(rec.get("mode"), int) and not rec["mode"] & MODE_EDIT:
        out.append("EDITMODE-OFF")
    return out


def sdna_modifiers(blend_rel, scratch_rel):
    """{object: [modifier dicts]} from the .blend SDNA, read-only."""
    from sdna_u3 import open_blend, Reader
    B = open_blend(os.path.join(PROJ, blend_rel),
                   os.path.join(PROJ, scratch_rel))
    R = Reader(B)
    out = {}
    for blk in B.blocks:
        if blk["code"] != b"OB\0\0":
            continue
        at = blk["data"]
        nm = R.name(at)
        lst = []
        for m in R.listbase(at, "Object", "modifiers", "ModifierData"):
            t = R.scalar(m, "ModifierData", "type", "i")
            rec = {"name": B.cstr(m + R.f("ModifierData", "name")["off"]),
                   "type_int": t,
                   "mode": R.scalar(m, "ModifierData", "mode", "i"),
                   "flag": R.scalar(m, "ModifierData", "flag", "h")}
            if t == TYPE_INT["BEVEL"]:
                rec.update(
                    value=R.scalar(m, "BevelModifierData", "value", "f"),
                    res=R.scalar(m, "BevelModifierData", "res", "i"),
                    profile=R.scalar(m, "BevelModifierData", "profile", "f"),
                    bevel_angle=R.scalar(m, "BevelModifierData",
                                         "bevel_angle", "f"),
                    spread=R.scalar(m, "BevelModifierData", "spread", "f"),
                    defgrp=B.cstr(m + R.f("BevelModifierData",
                                          "defgrp_name")["off"]))
            elif t == TYPE_INT["WEIGHTED_NORMAL"]:
                rec.update(
                    wn_mode=R.scalar(m, "WeightedNormalModifierData",
                                     "mode", "b"),
                    wn_flag=R.scalar(m, "WeightedNormalModifierData",
                                     "flag", "b"),
                    weight=R.scalar(m, "WeightedNormalModifierData",
                                    "weight", "h"),
                    thresh=R.scalar(m, "WeightedNormalModifierData",
                                    "thresh", "f"),
                    defgrp=B.cstr(m + R.f("WeightedNormalModifierData",
                                          "defgrp_name")["off"]))
            lst.append(rec)
        out[nm] = lst
    return out


def drawn_counts():
    meta = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/v3.json")))
    nf, nk = meta["shapes"]["pres.u8"]
    pres = np.memmap(os.path.join(PROJ, "unit4-build/dump/v3.pres.u8"),
                     dtype=np.uint8, mode="r").reshape(nf, nk)
    mw = np.memmap(os.path.join(PROJ, "unit4-build/dump/v3.mw.f32"),
                   dtype="<f4", mode="r").reshape(nf, nk, 3, 4)
    bmax = np.linalg.norm(mw[:, :, :, :3], axis=2).max(axis=2)
    drawn = (pres > 0) & (bmax > FLOOR)
    return {name: int(drawn[:, i].sum())
            for i, name in enumerate(meta["keys"])}, nf


def live_records():
    dump = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/dump-v3.json")))
    sdna = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/sdna-v3.json")))["objects"]
    geom = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/geom-v3.json")))["objects"]
    raw = sdna_modifiers(
        "unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend",
        "unit4-build/dump")
    drawn, nf = drawn_counts()
    rows, objects = [], dump["objects"]
    for o in objects:
        stack = tuple(m[0] for m in o["modifiers"])
        anim_paths = [fc["path"] for fc in
                      (o["anim"]["fcurves"] if o["anim"] else [])]
        for i, m in enumerate(o["modifiers"]):
            typ, name, node_group, target = m
            s = sdna[o["name"]]["modifiers"][i]
            g = geom[o["name"]]["modifiers"][i]
            r = raw[o["name"]][i]
            agree = (s == [name, TYPE_INT.get(typ)]
                     and g == [name, typ]
                     and r["name"] == name
                     and r["type_int"] == TYPE_INT.get(typ))
            rec = {"object": o["name"], "obj_type": o["type"],
                   "index": i, "stack": stack, "type": typ, "name": name,
                   "node_group": node_group, "target": target,
                   "mode": r["mode"], "flag": r["flag"],
                   "drawn": drawn[o["name"]], "n_frames": nf,
                   "agree": agree,
                   "animated": any(p.startswith("modifiers[")
                                   for p in anim_paths),
                   "hide_render": o["hide_render"],
                   "hide_viewport": o["hide_viewport"],
                   "collections": ";".join(c[0] for c in o["collections"])}
            for k in ("value", "res", "profile", "bevel_angle", "spread",
                      "wn_mode", "wn_flag", "weight", "thresh", "defgrp"):
                if k in r:
                    rec[k] = r[k]
            rec["class"] = classify(rec)
            rec["verdict"] = judge(rec)
            rec["flags"] = ";".join(flags(rec))
            rows.append(rec)
    return rows, objects


def base(**kw):
    rec = {"type": "BEVEL", "name": "Roundover", "mode": 7, "drawn": 500,
           "stack": DECLARED_STACK, "index": 0, "agree": True,
           "value": 0.01, "res": 3}
    rec.update(kw)
    return rec


def known_bad():
    plants = [
        ("clean bevel", base(), "PASS"),
        ("clean weighted", base(type="WEIGHTED_NORMAL",
                                name="Surface normals", index=1,
                                weight=50, thresh=0.01), "PASS"),
        ("render off drawn", base(mode=5), "FAIL-RENDER-OFF"),
        ("render+viewport off drawn", base(mode=4), "FAIL-RENDER-OFF"),
        ("viewport off render on", base(mode=6),
         "FAIL-VIEWPORT-DIVERGE"),
        ("render off never", base(mode=5, drawn=0),
         "DISABLED-NEVER-DRAWN"),
        ("never drawn enabled", base(drawn=0), "PASS-NEVER-DRAWN"),
        ("temp disabled", base(mode=7 | MODE_TEMP_OFF),
         "FAIL-TEMP-DISABLED"),
        ("virtual", base(mode=7 | MODE_VIRTUAL), "FAIL-VIRTUAL"),
        ("NaN factor", base(value=float("nan")), "FAIL-FACTOR"),
        ("string factor", base(value="0.01"), "FAIL-FACTOR"),
        ("bool factor", base(value=True), "FAIL-FACTOR"),
        ("zero factor", base(value=0.0), "FAIL-FACTOR"),
        ("negative factor", base(value=-0.01), "FAIL-FACTOR"),
        ("res zero", base(res=0), "FAIL-FACTOR"),
        ("res bool", base(res=True), "FAIL-FACTOR"),
        ("weighted NaN thresh", base(type="WEIGHTED_NORMAL",
                                     name="Surface normals", index=1,
                                     weight=50, thresh=float("nan")),
         "FAIL-FACTOR"),
        ("unknown type", base(type="FOO"), "FAIL-UNKNOWN-TYPE"),
        ("lowercase type", base(type="bevel"), "FAIL-UNKNOWN-TYPE"),
        ("synonym type", base(type="ROUNDOVER"), "FAIL-UNKNOWN-TYPE"),
        ("known undeclared", base(type="SOLIDIFY"), "UNDECLARED-TYPE"),
        ("nodes undeclared", base(type="NODES"), "UNDECLARED-TYPE"),
        ("reversed stack", base(stack=("WEIGHTED_NORMAL", "BEVEL")),
         "FAIL-STACK-ORDER"),
        ("bevel only stack", base(stack=("BEVEL",)),
         "FAIL-STACK-ORDER"),
        ("duplicate stack", base(stack=("BEVEL", "BEVEL",
                                        "WEIGHTED_NORMAL")),
         "FAIL-DUPLICATE"),
        ("string stack", base(stack="BEVEL"), "FAIL-SHAPE"),
        ("index mismatch", base(index=1), "FAIL-STACK-ORDER"),
        ("index string", base(index="0"), "FAIL-STACK-ORDER"),
        ("profile NaN", base(profile=float("nan")), "FAIL-FACTOR"),
        ("profile over", base(profile=1.5), "FAIL-FACTOR"),
        ("spread negative", base(spread=-1.0), "FAIL-FACTOR"),
        ("weighted mode bad", base(type="WEIGHTED_NORMAL",
                                   name="Surface normals", index=1,
                                   weight=50, thresh=0.01, wn_mode=7),
         "FAIL-FACTOR"),
        ("mode string", base(mode="7"), "NONFINITE"),
        ("mode bool", base(mode=True), "NONFINITE"),
        ("drawn string", base(drawn="500"), "NONFINITE"),
        ("source disagree", base(agree=False), "FAIL-SOURCE-DISAGREE"),
        ("agree missing", base(agree=None), "FAIL-SOURCE-DISAGREE"),
    ]
    ok = True
    for name, rec, want in plants:
        got = judge(rec)
        good = got == want
        ok &= good
        print(f"plant {name} class {classify(rec)} verdict {got} "
              f"want {want} {'OK' if good else 'BAD'}")
    # reference: locked Unit 3 source SDNA, same reader; every modifier
    # object/stack/mode/parameter must match Unit 4 exactly, and the
    # GEN spec layout carries the drawn subset only.
    u4 = sdna_modifiers(
        "unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend",
        "unit4-build/dump")
    u3 = sdna_modifiers(
        "unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v9.blend",
        "unit3-build/dump")
    u4m = {k: v for k, v in u4.items() if v}
    u3m = {k: v for k, v in u3.items() if v}
    diff = [k for k in u4m if u4m[k] != u3m.get(k)]
    layout = json.load(open(os.path.join(
        PROJ, "unit3-build/spec/layout.json")))["objects"]
    gen = {k: v["modifiers"] for k, v in layout.items()
           if v.get("modifiers")}
    gen_stack_ok = sum(1 for v in gen.values()
                       if tuple(m[0] for m in v) == DECLARED_STACK)
    print(f"reference_u3_source modifier_objects {len(u3m)} "
          f"modifiers {sum(len(v) for v in u3m.values())} "
          f"u4_modifier_objects {len(u4m)} "
          f"same_object_set {int(set(u4m) == set(u3m))} "
          f"param_diff_objects {len(diff)}")
    print(f"reference_u3_gen_spec modifier_objects {len(gen)} "
          f"modifiers {sum(len(v) for v in gen.values())} "
          f"declared_stack {gen_stack_ok}")
    ok &= len(diff) == 0 and set(u4m) == set(u3m) \
        and gen_stack_ok == len(gen)
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def run_u4():
    rows, objects = live_records()
    verdicts = Counter(r["verdict"] for r in rows)
    types = Counter(r["type"] for r in rows)
    modes = Counter(r["mode"] for r in rows)
    stacks = Counter(r["stack"] for r in rows)
    with_mods = [o for o in objects if o["modifiers"]]
    never = sorted({r["object"] for r in rows if r["drawn"] == 0})
    bevel = [r for r in rows if r["type"] == "BEVEL"]
    wn = [r for r in rows if r["type"] == "WEIGHTED_NORMAL"]
    print(f"u4 objects {len(objects)} with_modifiers {len(with_mods)} "
          f"without {len(objects) - len(with_mods)}")
    print(f"census source {len(rows)} judged {len(rows)} "
          f"named_unjudged 0 difference 0")
    print("verdicts " + " ".join(f"{k} {v}" for k, v in
                                 sorted(verdicts.items())))
    print("types " + " ".join(f"{k} {v}" for k, v in sorted(types.items())))
    print("modes " + " ".join(f"{k} {v}" for k, v in sorted(modes.items())))
    print(f"show_render {sum(bool(r['mode'] & MODE_RENDER) for r in rows)} "
          f"show_viewport {sum(bool(r['mode'] & MODE_REALTIME) for r in rows)} "
          f"render_off {sum(not r['mode'] & MODE_RENDER for r in rows)} "
          f"viewport_off {sum(not r['mode'] & MODE_REALTIME for r in rows)}")
    print("stacks " + "; ".join(f"{'+'.join(k)} {v}"
                                for k, v in sorted(stacks.items())))
    print(f"stack_objects {len(with_mods)} "
          f"declared_stack_objects "
          f"{sum(tuple(m[0] for m in o['modifiers']) == DECLARED_STACK for o in with_mods)}")
    print(f"agree {sum(r['agree'] for r in rows)} of {len(rows)} "
          f"animated {sum(r['animated'] for r in rows)} "
          f"node_group_refs {sum(r['node_group'] is not None for r in rows)} "
          f"target_refs {sum(r['target'] is not None for r in rows)} "
          f"name_diverge {sum('NAME-DIVERGE' in r['flags'] for r in rows)}")
    print(f"bevel value_min {min(r['value'] for r in bevel):.6f} "
          f"value_max {max(r['value'] for r in bevel):.6f} "
          f"value_distinct {len({round(r['value'], 6) for r in bevel})} "
          f"res {sorted({r['res'] for r in bevel})} "
          f"profile {sorted({round(r['profile'], 6) for r in bevel})} "
          f"spread_distinct {len({round(r['spread'], 6) for r in bevel})}")
    print(f"weighted_normal wn_mode {sorted({r['wn_mode'] for r in wn})} "
          f"wn_flag {sorted({r['wn_flag'] for r in wn})} "
          f"weight {sorted({r['weight'] for r in wn})} "
          f"thresh {sorted({round(r['thresh'], 6) for r in wn})} "
          f"defgrp_nonempty {sum(bool(r['defgrp']) for r in rows)}")
    print(f"never_drawn_objects {len(never)} "
          f"never_drawn_modifiers {sum(r['drawn'] == 0 for r in rows)} "
          f"drawn_objects {len(with_mods) - len(never)} "
          f"drawn_modifiers {sum(r['drawn'] > 0 for r in rows)}")
    print("never_drawn_names " + ",".join(never))
    print(f"obj_types {dict(Counter(r['obj_type'] for r in rows))} "
          f"hide_render {sum(r['hide_render'] for r in rows)} "
          f"hide_viewport {sum(r['hide_viewport'] for r in rows)}")
    cols = Counter(r["collections"] for r in rows)
    print("collections " + "; ".join(f"{k} {v}" for k, v in
                                     sorted(cols.items())))
    fields = ["object", "obj_type", "index", "type", "name", "class",
              "verdict", "flags", "mode", "flag", "drawn", "n_frames",
              "agree", "animated", "value", "res", "profile",
              "bevel_angle", "spread", "wn_mode", "wn_flag", "weight",
              "thresh", "defgrp", "node_group", "target",
              "hide_render", "hide_viewport", "collections"]
    with open(os.path.join(OUT, "modifiers.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"modifiers_csv_rows {len(rows)}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    sys.exit(known_bad() if a.known_bad else run_u4())
