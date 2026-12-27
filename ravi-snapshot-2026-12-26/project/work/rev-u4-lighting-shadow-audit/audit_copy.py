#!/usr/bin/env python3
"""Unit 4 lighting/shadow audit (read-only prep).

Rules (section_zero_standards, environment rung): workshop lighting
and shadow look identical everywhere the workshop appears; one sun
on contract (Window wash, SUN, energy 2.87, colour 1.0/0.93/0.82,
shadow on, rotation 0.6879/0/-1.1325, kit/WORKSHOP_SET.md); no
silent light animation. Annotation geometry (leaders, grids) casts
no shadow (kit/leader_rig.py, kit/grid_asset.py visible_shadow off).

Judge, from the dumps only (no Blender):
- census: every Unit 4 dump key classified light (type LIGHT,
  judged), emissive-name prop (lamp/spill/glint/ray/radial light/
  passing light/glow, judged), near-miss named, or other named
  unjudged; arithmetic source = judged + named unjudged.
- light set: exactly one LIGHT; energy/colour channels constant
  and on contract every frame; rotation/matrix constant; shadow
  on; no data/object animation, constraints or hide.
- shadow setup: every inventory object's cycles shadow visibility,
  shadow catcher, holdout; common-name diffs vs Unit 3 source.
- world/ambient: world colour/nodes/anim, exposure/gamma, Cycles
  bounces/light_tree (emission can or cannot light neighbours).
- emissive-as-light: every material's emission node + node anim;
  emissive-name props' drawn spans and materials.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re, sys
from collections import Counter
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
SUN = {"energy": 2.87, "color": (1.0, 0.93, 0.82),
       "rot": (0.6879456, 0.0, -1.1324596)}
EMISSIVE = re.compile(r"\blamp\b|\bspill\b|\bglint\b|\bray\b|"
                      r"radial light|passing light|pilot light|"
                      r"garden light|\bglow\b", re.I)
BROAD = re.compile(r"light|sun|shadow|wash|highlight|window|amber|"
                   r"beam|bright|shine|sunlit", re.I)


def classify(keys, types):
    """Judged = LIGHT type or emissive-name prop; near-miss = broad
    light token named; other named unjudged."""
    light, emissive, near, other = [], [], [], []
    for k in keys:
        if types.get(k) == "LIGHT":
            light.append(k)
        elif EMISSIVE.search(k):
            emissive.append(k)
        elif BROAD.search(k):
            near.append(k)
        else:
            other.append(k)
    return light, emissive, near, other


def judge_light(rec):
    """rec: name,type,energy (lo,hi),color [(lo,hi)]x3,rot,
    matrix_spread,shadow,anim,hide. One verdict, by name."""
    vals = [rec["energy"][0], rec["energy"][1], *rec["rot"]]
    vals += [x for pair in rec["color"] for x in pair]
    if not np.isfinite(vals).all():
        return "NONFINITE"
    if rec["type"] != "SUN":
        return "FAIL-TYPE"
    if not rec["shadow"]:
        return "FAIL-SHADOW-OFF"
    if rec["hide"]:
        return "FAIL-HIDDEN"
    if rec["anim"]:
        return "FAIL-ANIMATED"
    if rec["energy"][1] - rec["energy"][0] > 1e-4:
        return "FAIL-ANIMATED-ENERGY"
    if max(hi - lo for lo, hi in rec["color"]) > 1e-4:
        return "FAIL-ANIMATED-COLOR"
    if rec["matrix_spread"] > 1e-5:
        return "FAIL-ANIMATED-ROTATION"
    if abs(rec["energy"][0] - SUN["energy"]) > 1e-3:
        return "FAIL-ENERGY"
    if max(abs(rec["color"][i][0] - SUN["color"][i])
           for i in range(3)) > 1e-3:
        return "FAIL-COLOR"
    if max(abs(np.array(rec["rot"]) - np.array(SUN["rot"]))) > 1e-3:
        return "FAIL-ROTATION"
    return "PASS"


def judge_light_set(recs):
    if len(recs) == 0:
        return "FAIL-NO-LIGHT"
    if len(recs) > 1:
        return "FAIL-SECOND-LIGHT"
    return judge_light(recs[0])


def euler_xyz(m):
    r = m / np.maximum(np.linalg.norm(m, axis=0), 1e-12)
    y = math.asin(max(-1.0, min(1.0, -r[2, 0])))
    x = math.atan2(r[2, 1], r[2, 2])
    z = math.atan2(r[1, 0], r[0, 0])
    return (x, y, z)


def load_dump(dumpdir, stem):
    meta = json.load(open(os.path.join(dumpdir, stem + ".json")))
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(dumpdir, stem + ".mw.f32"), dtype="<f4",
                   mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dumpdir, stem + ".pres.u8"), dtype="u1",
                     mode="r").reshape(nf, nk)
    nch = meta["shapes"]["ch.f32"][1]
    ch = np.memmap(os.path.join(dumpdir, stem + ".ch.f32"), dtype="<f4",
                   mode="r").reshape(nf, nch)
    return meta, mw, pres, ch


def light_record(meta, mw, ch, name, inv_obj=None):
    chans = {}
    for suffix in ("energy", "color0", "color1", "color2"):
        ci = meta["channels"].index(name + "|" + suffix)
        vals = np.asarray(ch[:, ci], dtype=np.float64)
        chans[suffix] = (float(vals.min()), float(vals.max()))
    k = meta["keys"].index(name)
    mall = np.asarray(mw[:, k], dtype=np.float64)
    anim = False
    shadow, hide, ltype = True, False, "SUN"
    if inv_obj is not None:
        d = inv_obj["data"]
        shadow, ltype = d["shadow"], d["light_type"]
        hide = bool(inv_obj["hide_render"])
        anim = bool(d.get("anim") or inv_obj.get("anim")
                    or inv_obj.get("constraints"))
    return {"name": name, "type": ltype,
            "energy": chans["energy"],
            "color": [chans["color0"], chans["color1"],
                      chans["color2"]],
            "rot": euler_xyz(mall[0][:, :3]),
            "pos": tuple(float(x) for x in mall[0][:, 3]),
            "matrix_spread": float(np.abs(mall - mall[0]).max()),
            "shadow": shadow, "anim": anim, "hide": hide}


def drawn_span(meta, mw, pres, name):
    k = meta["keys"].index(name)
    m = np.asarray(mw[:, k], dtype=np.float64)
    basis = np.linalg.norm(m[:, :, :3], axis=1).max(axis=1)
    drawn = (np.asarray(pres[:, k]) > 0) & np.isfinite(basis) \
        & (basis > 1e-3)
    idx = np.flatnonzero(drawn)
    return (int(drawn.sum()),
            int(idx[0]) + 1 if len(idx) else 0,
            int(idx[-1]) + 1 if len(idx) else 0)


def good_rec(**kw):
    rec = {"name": "Window wash", "type": "SUN",
           "energy": (2.87, 2.87),
           "color": [(1.0, 1.0), (0.93, 0.93), (0.82, 0.82)],
           "rot": SUN["rot"], "pos": (-6.0, -3.0, 9.0),
           "matrix_spread": 0.0, "shadow": True,
           "anim": False, "hide": False}
    rec.update(kw)
    return rec


def known_bad():
    ok = True
    # locked Unit 3 GEN reference through the same code path
    meta3, mw3, pres3, ch3 = load_dump(
        os.path.join(PROJ, "unit3-build/dump-gen"), "gen")
    light3, em3, near3, other3 = classify(meta3["keys"],
                                          meta3["types"])
    rec3 = light_record(meta3, mw3, ch3, light3[0])
    v3 = judge_light_set([rec3])
    print("reference u3-gen keys %d lights %d %s verdict %s "
          "energy %.4f..%.4f matrix_spread %.6f"
          % (len(meta3["keys"]), len(light3), light3, v3,
             rec3["energy"][0], rec3["energy"][1],
             rec3["matrix_spread"]))
    ok &= len(light3) == 1 and v3 == "PASS"
    # plants through classify+judge together
    keys = ["Window wash", "Fill light", "window wash", "Sun lamp",
            "Lamp | opal glass", "Glint", "Glowworm", "B037 | Parallel"]
    types = {"Window wash": "LIGHT", "Fill light": "LIGHT",
             "window wash": "MESH", "Sun lamp": "MESH",
             "Lamp | opal glass": "MESH", "Glint": "MESH",
             "Glowworm": "MESH", "B037 | Parallel": "MESH"}
    light, emissive, near, other = classify(keys, types)
    print("plant classify light", light, "emissive", emissive,
          "near", near, "other", other)
    ok &= light == ["Window wash", "Fill light"]
    ok &= emissive == ["Sun lamp", "Lamp | opal glass", "Glint"]
    ok &= near == ["window wash"] and other == ["Glowworm",
                                                "B037 | Parallel"]
    # second light: the set judge refuses by name
    second = judge_light_set([good_rec(),
                              good_rec(name="Fill light")])
    print("plant second light", second)
    ok &= second == "FAIL-SECOND-LIGHT"
    print("plant no light", judge_light_set([]))
    ok &= judge_light_set([]) == "FAIL-NO-LIGHT"
    for label, rec, want in [
            ("reference sun", good_rec(), "PASS"),
            ("animated energy", good_rec(energy=(2.87, 3.40)),
             "FAIL-ANIMATED-ENERGY"),
            ("animated colour",
             good_rec(color=[(1.0, 1.0), (0.93, 1.0), (0.82, 0.82)]),
             "FAIL-ANIMATED-COLOR"),
            ("animated rotation", good_rec(matrix_spread=0.02),
             "FAIL-ANIMATED-ROTATION"),
            ("shadow off", good_rec(shadow=False), "FAIL-SHADOW-OFF"),
            ("point type", good_rec(type="POINT"), "FAIL-TYPE"),
            ("hidden", good_rec(hide=True), "FAIL-HIDDEN"),
            ("data anim", good_rec(anim=True), "FAIL-ANIMATED"),
            ("energy drift", good_rec(energy=(3.40, 3.40)),
             "FAIL-ENERGY"),
            ("nan energy",
             good_rec(energy=(float("nan"), float("nan"))),
             "NONFINITE")]:
        v = judge_light(rec)
        print("plant", label, v)
        ok &= v == want
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def u4():
    inv = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/dump-v3.json")))
    meta, mw, pres, ch = load_dump(
        os.path.join(PROJ, "unit4-build/dump"), "v3")
    keys, types = meta["keys"], meta["types"]
    light, emissive, near, other = classify(keys, types)
    judged = len(light) + len(emissive)
    print("census keys %d judged %d light %d emissive %d near-miss %d "
          "other %d difference %d"
          % (len(keys), judged, len(light), len(emissive), len(near),
             len(other), len(keys) - judged - len(near) - len(other)))
    print("named unjudged", len(near) + len(other))
    print("near-miss named:", ", ".join(sorted(near)))
    # light set
    inv_by = {o["name"]: o for o in inv["objects"]}
    recs = [light_record(meta, mw, ch, n, inv_by.get(n))
            for n in light]
    print("lights %d verdict %s" % (len(recs),
                                    judge_light_set(recs)))
    for r in recs:
        o = inv_by[r["name"]]
        print("light %s type %s energy %.4f..%.4f color %s shadow %s "
              "rot %s pos %s matrix_spread %.6f data_anim %s "
              "object_anim %s constraints %d hide_render %s users %d "
              "size %.4f lib %s"
              % (r["name"], r["type"], r["energy"][0], r["energy"][1],
                 [(round(lo, 4), round(hi, 4)) for lo, hi in r["color"]],
                 r["shadow"], [round(x, 4) for x in r["rot"]],
                 [round(x, 3) for x in r["pos"]], r["matrix_spread"],
                 bool(o["data"].get("anim")), bool(o.get("anim")),
                 len(o.get("constraints") or []), o["hide_render"],
                 o["data"]["users"], o["data"]["size"], o["lib"]))
    # emissive-name props judged: drawn span, materials, shadow flag
    rows = []
    for n in sorted(emissive):
        base = re.sub(r"#\d+$", "", n)
        o = inv_by.get(base)
        drawn, first, last = drawn_span(meta, mw, pres, n)
        mats = (o.get("materials") or []) if o else []
        emit = [m for m in mats
                if inv["materials"].get(m, {}).get("nodes")
                and "ShaderNodeEmission"
                in inv["materials"][m]["nodes"]["types"]]
        manim = [m for m in mats
                 if (inv["materials"].get(m, {}).get("nodes") or {})
                 .get("anim")]
        rows.append({"name": n, "type": types[n], "drawn": drawn,
                     "first": first, "last": last,
                     "materials": ";".join(mats),
                     "emission_materials": len(emit),
                     "animated_materials": len(manim),
                     "shadow_vis": o["cycles_vis"]["shadow"]
                     if o else ""})
    with open(os.path.join(OUT, "emissive.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("emissive.csv rows", len(rows))
    print("emissive drawn>0 %d drawn0 %d animated-material rows %d"
          % (sum(r["drawn"] > 0 for r in rows),
             sum(r["drawn"] == 0 for r in rows),
             sum(r["animated_materials"] > 0 for r in rows)))
    for r in rows:
        if r["drawn"] > 0:
            print("emissive %s type %s drawn %d f%d..f%d materials %s "
                  "animated %d shadow_vis %s"
                  % (r["name"], r["type"], r["drawn"], r["first"],
                     r["last"], r["materials"] or "-",
                     r["animated_materials"], r["shadow_vis"]))
    # shadow setup census over inventory objects
    objs = inv["objects"]
    by = Counter((o["type"], o["cycles_vis"]["shadow"])
                 for o in objs)
    print("inventory objects %d shadow_vis true %d false %d"
          % (len(objs),
             sum(o["cycles_vis"]["shadow"] for o in objs),
             sum(not o["cycles_vis"]["shadow"] for o in objs)))
    for t in sorted({o["type"] for o in objs}):
        print("shadow_vis %s true %d false %d"
              % (t, by.get((t, True), 0), by.get((t, False), 0)))
    print("shadow_catcher %s holdout %d hide_render %d "
          "camera_vis false %s"
          % ([o["name"] for o in objs if o["shadow_catcher"]],
             sum(o["holdout"] for o in objs),
             sum(o["hide_render"] for o in objs),
             [o["name"] for o in objs
              if not o["cycles_vis"]["camera"]]))
    false_fam = Counter(re.split(r"[|•]", o["name"])[0].strip()
                        for o in objs
                        if not o["cycles_vis"]["shadow"])
    print("shadow false families", sorted(false_fam.items(),
          key=lambda kv: (-kv[1], kv[0]))[:12])
    # common-name shadow diffs vs Unit 3 source inventory
    u3 = {o["name"]: o for o in json.load(open(os.path.join(
        PROJ, "unit3-build/dump/dump-v9.json")))["objects"]}
    common = set(inv_by) & set(u3)
    diff = [n for n in common
            if inv_by[n]["cycles_vis"]["shadow"]
            != u3[n]["cycles_vis"]["shadow"]]
    print("common names vs u3-source %d shadow diffs %d "
          "u3true-u4false %d u3false-u4true %d"
          % (len(common), len(diff),
             sum(u3[n]["cycles_vis"]["shadow"]
                 and not inv_by[n]["cycles_vis"]["shadow"]
                 for n in diff),
             sum(not u3[n]["cycles_vis"]["shadow"]
                 and inv_by[n]["cycles_vis"]["shadow"]
                 for n in diff)))
    print("shadow diff families",
          sorted(Counter(re.split(r"[|•.]", n)[0].strip()
                         for n in diff).items(),
                 key=lambda kv: (-kv[1], kv[0])))
    print("shadow diff u3false-u4true named:",
          sorted(n for n in diff
                 if not u3[n]["cycles_vis"]["shadow"]))
    print("shadow diff Fleet named:",
          sorted(n for n in diff if n.startswith("Fleet")))
    # world / ambient / cycles terms
    w, sc = inv["world"], inv["scene"]
    print("world %s color %s use_nodes %s anim %s exposure %.3f "
          "gamma %.3f" % (w["name"], w["color"], w["use_nodes"],
                          bool(w.get("anim")), sc["exposure"],
                          sc["gamma"]))
    print("cycles", sc["cycles"])
    for layer, colls in sc["view_layer_collections"].items():
        print("view layer %s camera-light excluded %s"
              % (layer, [c[1] for c in colls
                         if "Camera & light" in c[0]]))
    # materials census: emission node + node animation
    mats = inv["materials"]
    emit = [n for n, m in mats.items()
            if m.get("nodes")
            and "ShaderNodeEmission" in m["nodes"]["types"]]
    manim = [n for n in emit if mats[n]["nodes"].get("anim")]
    paths = Counter()
    for n in manim:
        for fc in mats[n]["nodes"]["anim"]["fcurves"]:
            paths[fc["path"].split(".")[0]] += 1
    print("materials %d emission-node %d animated-emission %d"
          % (len(mats), len(emit), len(manim)))
    print("animated node paths", sorted(paths.items(),
          key=lambda kv: (-kv[1], kv[0])))
    lm = [c for c in meta["channels"] if c.startswith("look|mat|")]
    print("look mat channels %d" % len(lm))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    sys.exit(known_bad() if a.known_bad else u4())
