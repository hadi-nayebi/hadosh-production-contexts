#!/usr/bin/env python3
"""Unit 4 workshop-look audit (read-only prep).

Standard (section_zero_standards decision ladder, environment rung):
the same environment has the same look everywhere it appears --
workshop lighting, shadow method/softness, materials, the permanent
LANGUAGE MODELS sign. kit/WORKSHOP_SET.md: the workshop is one linked
set (kit/workshop_set.blend, linked into locked Unit 3 GEN); the
Window wash sun (energy 2.87, colour 1.0/0.93/0.82, angle 0.0105,
rotation 0.6879/0/-1.1325), the sign, set materials and the render
preset are never per-unit overrides.

Judge, from the dumps only (no Blender):
- census: every Unit 4 dump key classified set-member (judged),
  near-miss named with why, or other named unjudged; arithmetic
  source = judged + named unjudged.
- membership: Unit 4 objects in the set collections (kit/check_set.py
  KEEP) vs the set file's objects (kit/blend_census.py, plain
  Python): common / EXTRA in Unit 4 / MISSING from Unit 4.
- per common member: drawn frames, settled place and basis vs the
  locked Unit 3 GEN c01 dump; static members judged place/scale,
  animated members named ANIMATED (frame alignment across units is
  not a look), drawn-nowhere ABSENT, non-finite NONFINITE.
- light rig: every LIGHT object; sun energy/colour channels constant
  and on contract, rotation on contract, shadow on.
- shadow/render: scene engine/Cycles/view/world vs kit preset.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re, sys
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJ, "kit"))
import blend_census

KEEP = ['00  •  Camera & light', '01  •  Atelier', '02  •  Cherry workbench',
        '03  •  Brush jar', '05  •  Terminal & keyboard',
        '06  •  B007   /   The idea', '10  •  B008   /   Ceramic tray']
SUN = {"energy": 2.87, "color": (1.0, 0.93, 0.82),
       "rot": (0.6879456, 0.0, -1.1324596)}
BROAD = re.compile(r"lamp|light|sun|shadow|glow|wash|atelier|bench|"
                   r"workshop|room|window|spill|glint|\bray\b", re.I)


def base_name(key):
    return re.sub(r"#\d+$", "", key)


def classify(keys, members):
    """members: set-collection object names. Judged = member or its
    #n instance key; near-miss = broad look token, named; other named."""
    judged, near, other = [], [], []
    for k in keys:
        if base_name(k) in members:
            judged.append(k)
        elif BROAD.search(k):
            near.append(k)
        else:
            other.append(k)
    return judged, near, other


def load_dump(dumpdir, stem):
    meta = json.load(open(os.path.join(dumpdir, stem + ".json")))
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(dumpdir, stem + ".mw.f32"), dtype="<f4",
                   mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dumpdir, stem + ".pres.u8"), dtype="u1",
                     mode="r").reshape(nf, nk)
    col = np.memmap(os.path.join(dumpdir, stem + ".col.f32"), dtype="<f4",
                    mode="r").reshape(nf, nk, 4)
    nch = meta["shapes"]["ch.f32"][1]
    ch = np.memmap(os.path.join(dumpdir, stem + ".ch.f32"), dtype="<f4",
                   mode="r").reshape(nf, nch)
    return meta, mw, pres, col, ch


def stats(name, keys, mw, pres):
    k = keys.index(name)
    m = np.asarray(mw[:, k], dtype=np.float64)
    axes = np.linalg.norm(m[:, :, :3], axis=1)
    basis = axes.max(axis=1)
    present = np.asarray(pres[:, k]) > 0
    drawn = present & np.isfinite(basis) & (basis > 1e-3)
    pos = m[:, :, 3]
    return {"name": name, "frames": len(drawn), "drawn": int(drawn.sum()),
            "nonfinite": int((present & ~np.isfinite(basis)).sum()),
            "pos": np.median(pos[drawn], axis=0) if drawn.any() else pos[0],
            "pos_range": float(np.ptp(pos[drawn], axis=0).max()) if drawn.any() else 0.0,
            "axes": np.median(axes[drawn], axis=0) if drawn.any() else np.zeros(3),
            "basis_range": float(np.ptp(basis[drawn])) if drawn.any() else 0.0}


def judge(s, ref):
    """ref: stats dict from locked Unit 3 GEN, or None if not in set."""
    if ref is None:
        return "EXTRA"
    if s["nonfinite"] > 0:
        return "NONFINITE"
    if s["drawn"] == 0 and ref["drawn"] > 0:
        return "ABSENT"
    if s["pos_range"] > 0.01 or ref["pos_range"] > 0.01 \
            or s["basis_range"] > 0.01 or ref["basis_range"] > 0.01:
        return "ANIMATED"
    if np.linalg.norm(s["pos"] - ref["pos"]) > 0.01:
        return "MOVED"
    ratio = np.where(ref["axes"] > 1e-6, s["axes"] / np.maximum(ref["axes"], 1e-9), 1.0)
    if (ratio < 0.99).any() or (ratio > 1.01).any():
        return "SCALED"
    return "PASS"


def judge_light(energy, color, rot, shadow, light_type):
    if light_type != "SUN":
        return "FAIL-TYPE"
    if not shadow:
        return "FAIL-SHADOW-OFF"
    if not np.isfinite([energy, *color, *rot]).all():
        return "NONFINITE"
    if abs(energy - SUN["energy"]) > 1e-3:
        return "FAIL-ENERGY"
    if max(abs(np.array(color) - np.array(SUN["color"]))) > 1e-3:
        return "FAIL-COLOR"
    if max(abs(np.array(rot) - np.array(SUN["rot"]))) > 1e-3:
        return "FAIL-ROTATION"
    return "PASS"


def euler_xyz(m):
    """XYZ euler from a 3x3 rotation (columns scaled out)."""
    r = m / np.maximum(np.linalg.norm(m, axis=0), 1e-12)
    y = math.asin(max(-1.0, min(1.0, -r[2, 0])))
    x = math.atan2(r[2, 1], r[2, 2])
    z = math.atan2(r[1, 0], r[0, 0])
    return (x, y, z)


def reference():
    ref_names = blend_census.census(os.path.join(PROJ, "kit/workshop_set.blend"))["objects"]
    meta, mw, pres, col, ch = load_dump(os.path.join(PROJ, "unit3-build/dump-gen"), "gen")
    ref = {n: stats(n, meta["keys"], mw, pres) for n in ref_names}
    return ref_names, meta, ref


def known_bad():
    ref_names, meta3, ref = reference()
    ok = True
    # locked Unit 3 workshop passes: every set member judged vs itself
    from collections import Counter
    verdicts = Counter(judge(ref[n], ref[n]) for n in ref_names)
    print("reference verdicts", dict(sorted(verdicts.items())))
    ok &= verdicts.get("MOVED", 0) == 0 and verdicts.get("ABSENT", 0) == 0 \
        and verdicts.get("NONFINITE", 0) == 0 and verdicts.get("SCALED", 0) == 0
    # plants through classify+judge together
    members = {"Window wash", "Oiled floorboard", "Models | panel"}
    keys = ["Window wash", "Oiled floorboard", "Models | panel",
            "Models | panel#2", "window wash", "Lamp | fitting",
            "B037 | Parallel", "Set rest | Back bench sign"]
    judged, near, other = classify(keys, members)
    print("plant classify judged", judged, "near", near, "other", other)
    ok &= "window wash" not in judged and "window wash" in near
    ok &= "Models | panel#2" in judged and "Lamp | fitting" in near
    base = {"name": "Oiled floorboard", "frames": 60, "drawn": 60,
            "nonfinite": 0, "pos": np.array([0.0, 0.0, 0.0]),
            "pos_range": 0.0, "axes": np.ones(3), "basis_range": 0.0}
    plants = []
    p = dict(base); p["pos"] = np.array([0.5, 0.0, 0.0]); plants.append(("moved member", p, "MOVED"))
    p = dict(base); p["drawn"] = 0; plants.append(("missing/hidden member", p, "ABSENT"))
    p = dict(base); p["axes"] = np.array([0.5, 1.0, 1.0]); plants.append(("shrunk member", p, "SCALED"))
    p = dict(base); p["nonfinite"] = 3; plants.append(("nan member", p, "NONFINITE"))
    plants.append(("extra member", dict(base, name="Lamp | fitting"), None))
    for label, s, want in plants:
        v = judge(s, base if want else None)
        print("plant", label, v); ok &= v == (want or "EXTRA")
    # light plants: moved sun / shadow off / energy drift / NaN
    good = judge_light(2.87, SUN["color"], SUN["rot"], True, "SUN")
    print("plant light reference", good); ok &= good == "PASS"
    for label, args, want in [
            ("moved sun", (2.87, SUN["color"], (0.9, 0.0, -1.1324596), True, "SUN"), "FAIL-ROTATION"),
            ("shadow off", (2.87, SUN["color"], SUN["rot"], False, "SUN"), "FAIL-SHADOW-OFF"),
            ("energy drift", (3.40, SUN["color"], SUN["rot"], True, "SUN"), "FAIL-ENERGY"),
            ("colour drift", (2.87, (1.0, 1.0, 1.0), SUN["rot"], True, "SUN"), "FAIL-COLOR"),
            ("nan energy", (float("nan"), SUN["color"], SUN["rot"], True, "SUN"), "NONFINITE")]:
        v = judge_light(*args); print("plant", label, v); ok &= v == want
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def u4():
    from collections import Counter
    ref_names, meta3, ref = reference()
    ref_set = set(ref_names)
    inv = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
    members = {o["name"] for o in inv["objects"]
               if any(c[0] in KEEP for c in o["collections"])}
    meta, mw, pres, col, ch = load_dump(os.path.join(PROJ, "unit4-build/dump"), "v3")
    keys = meta["keys"]
    judged, near, other = classify(keys, members | ref_set)
    print("census keys %d judged %d near-miss %d other %d difference %d"
          % (len(keys), len(judged), len(near), len(other),
             len(keys) - len(judged) - len(near) - len(other)))
    print("named unjudged", len(near) + len(other))
    print("near-miss named:", ", ".join(sorted(near)))
    common = sorted(members & ref_set)
    extra = sorted(members - ref_set)
    missing = sorted(ref_set - members)
    print("membership set %d u4-set-collections %d common %d extra %d missing %d"
          % (len(ref_set), len(members), len(common), len(extra), len(missing)))
    print("extra:", ", ".join(extra))
    print("missing:", ", ".join(missing))
    rows = []
    for n in common:
        s = stats(n, keys, mw, pres)
        v = judge(s, ref[n])
        rows.append({"name": n, "verdict": v, "drawn": s["drawn"],
                     "frames": s["frames"], "ref_drawn": ref[n]["drawn"],
                     "ref_frames": ref[n]["frames"],
                     "pos_dev": round(float(np.linalg.norm(s["pos"] - ref[n]["pos"])), 4),
                     "pos_range": round(s["pos_range"], 4),
                     "ref_pos_range": round(ref[n]["pos_range"], 4),
                     "basis_ratio": round(float(np.max(s["axes"]) /
                                                max(np.max(ref[n]["axes"]), 1e-9)), 4),
                     "nonfinite": s["nonfinite"]})
    verdicts = Counter(r["verdict"] for r in rows)
    print("member verdicts", dict(sorted(verdicts.items())))
    for v in ("ABSENT", "MOVED", "SCALED", "NONFINITE"):
        names = [r["name"] for r in rows if r["verdict"] == v]
        if names:
            print(v, len(names), ", ".join(names))
    anim = [r["name"] for r in rows if r["verdict"] == "ANIMATED"]
    print("ANIMATED named", len(anim), ", ".join(anim))
    notfull = [(r["name"], r["drawn"]) for r in rows
               if r["verdict"] == "PASS" and r["drawn"] != r["frames"]]
    print("PASS not drawn every frame", len(notfull), notfull)
    print("PASS drawn full", sum(1 for r in rows if r["verdict"] == "PASS"
                                 and r["drawn"] == r["frames"]))
    static = [r for r in rows if r["verdict"] in ("PASS", "MOVED", "SCALED")]
    if static:
        print("static pos_dev max %.4f basis_ratio range %.4f..%.4f"
              % (max(r["pos_dev"] for r in static),
                 min(r["basis_ratio"] for r in static),
                 max(r["basis_ratio"] for r in static)))
    with open(os.path.join(OUT, "members.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("members.csv rows", len(rows))
    # light rig
    lights = [o for o in inv["objects"] if o["type"] == "LIGHT"]
    print("lights", len(lights), [o["name"] for o in lights])
    for o in lights:
        d = o["data"]
        chans = {}
        for suffix in ("energy", "color0", "color1", "color2"):
            ci = meta["channels"].index(o["name"] + "|" + suffix)
            vals = np.asarray(ch[:, ci], dtype=np.float64)
            chans[suffix] = (float(vals.min()), float(vals.max()))
        k = keys.index(o["name"])
        m0 = np.asarray(mw[0, k], dtype=np.float64)
        rot = euler_xyz(m0[:, :3])
        pos = m0[:, 3]
        # rotation/pos constant over frames?
        mall = np.asarray(mw[:, k], dtype=np.float64)
        spread = float(np.abs(mall - mall[0]).max())
        v = judge_light(d["energy"], d["color"], rot, d["shadow"], d["light_type"])
        print("light %s type %s energy %.4f color %s shadow %s rot %s pos %s "
              "matrix_spread %.6f verdict %s"
              % (o["name"], d["light_type"], d["energy"],
                 [round(c, 4) for c in d["color"]], d["shadow"],
                 [round(r, 4) for r in rot], [round(p, 3) for p in pos], spread, v))
        for suffix, (lo, hi) in chans.items():
            print("  channel %s min %.4f max %.4f" % (suffix, lo, hi))
    # shadow / render settings vs kit preset
    sc = inv["scene"]
    print("scene engine %s view %s look %s exposure %.3f gamma %.3f world %s %s"
          % (sc["engine"], sc["view_transform"], sc["look"], sc["exposure"],
             sc["gamma"], inv["world"]["name"], inv["world"]["color"]))
    print("cycles", sc["cycles"])
    print("libraries", inv["libraries"], "counts libraries", inv["counts"]["libraries"])
    # set materials: names used by common members vs set file materials
    set_mats = set(blend_census.census(
        os.path.join(PROJ, "kit/workshop_set.blend"))["materials"])
    used = set()
    for o in inv["objects"]:
        if o["name"] in common:
            used.update(o.get("materials") or [])
    print("set materials %d used-by-common %d not-in-set %d"
          % (len(set_mats), len(used), len(used - set_mats)))
    if used - set_mats:
        print("materials not in set:", ", ".join(sorted(used - set_mats)))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    sys.exit(known_bad() if a.known_bad else u4())
