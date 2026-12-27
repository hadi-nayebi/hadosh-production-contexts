#!/usr/bin/env python3
"""Unit 4 material/look audit (read-only prep).

Rules: environment look identical within the workshop; colour exists
only to cut confusion; same kind never looks different in nearby
scenes. Label/axis role colour is the label and boat-colour audits'
scope and is NOT judged here; this audit judges, for every drawn
renderable key (MESH/CURVE/FONT, instance #n keys judged through
their base object's slots): material presence, Blender-default
material, object-colour and material look-channel animation while
drawn (a one-frame colour step outside the declared highlight
families is a jump), duplicate-copy agreement, shared vs local
materials, emission/blend/alpha facts. Drawn EMPTY/CAMERA/LIGHT
keys are near-miss named (rig, no material surface); never-drawn
keys are named unjudged. Census universe: every dump key.

Declared animated-look families (already audited elsewhere, named
here, never silently passed): Map boat materials (boat-colour
audit), Speed grid Glow materials (origin-grid pulse audit), the
B048 deep-teal mix. Any other animated look is ANIMATED-OTHER.
Material diffuse is not the rendered colour (emission node inputs
are not stored except the look channels); a grey diffuse on an
emission material is named, not failed. A Blender-default material
is: default name (Material[.NNN]) or exact default grey diffuse
with no emission node and no look channels.

  audit.py --known-bad  plants through classify()+judge() + locked
                        Unit 3 C1 reference object-colour behaviour
  audit.py --u4         Unit 4 dump v3, census + materials.csv
"""
import argparse, csv, json, math, os, re
from collections import Counter, defaultdict
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
RENDERABLE = {"MESH", "CURVE", "FONT"}
JUMP = 0.25          # one-frame linear colour step, declared families aside
EPS = 1e-6
DEFAULT_GREY = 0.8


def look_family(mat):
    if mat.startswith("Map | "):
        return "boat-map"
    if mat.startswith("Speed grid | "):
        return "grid-glow"
    if mat == "B048 | Glow in deep teal":
        return "b048-mix"
    return "other"


def classify(name, typ, drawn):
    """(role, reason). Universe is every dump key, never a keyword."""
    if not drawn:
        return "never-drawn", "named unjudged, not drawn any frame"
    if typ in RENDERABLE:
        return "judged", ""
    return "near-miss", "drawn %s rig, no material surface" % typ


def is_default(mat):
    if re.match(r"^Material(\.\d+)?$", mat["name"]):
        return True
    d = mat["diffuse"]
    grey = all(abs(c - DEFAULT_GREY) < 1e-6 for c in d[:3])
    return bool(grey and "ShaderNodeEmission" not in mat["node_types"]
                and not mat["look_range"])


def judge(rec):
    """rec: name, materials[], obj_range, obj_step. Returns verdict."""
    vals = [rec["obj_range"], rec["obj_step"]]
    for m in rec["materials"]:
        vals += list(m["diffuse"]) + [m["look_range"], m["look_step"]]
    if not all(math.isfinite(v) for v in vals):
        return "NONFINITE"
    if not rec["materials"] or any(m["name"] is None
                                   for m in rec["materials"]):
        return "FAIL-NO-MATERIAL"
    if any(is_default(m) for m in rec["materials"]):
        return "FAIL-DEFAULT"
    if rec["obj_step"] > JUMP:
        return "FAIL-JUMP"
    if any(m["look_step"] > JUMP and look_family(m["name"]) == "other"
           for m in rec["materials"]):
        return "FAIL-JUMP"
    animated = rec["obj_range"] > EPS or any(
        m["look_range"] > EPS for m in rec["materials"])
    if animated:
        fams = {look_family(m["name"]) for m in rec["materials"]
                if m["look_range"] > EPS}
        if rec["obj_range"] > EPS or "other" in fams:
            return "ANIMATED-OTHER"
        return "PASS-ANIMATED-DECLARED"
    if any(all(abs(c - DEFAULT_GREY) < 1e-6 for c in m["diffuse"][:3])
           for m in rec["materials"]):
        return "GREY-DIFFUSE-NAMED"
    return "PASS"


def mat_rec(name, diffuse=(0.2, 0.3, 0.4, 1.0),
            nodes=("ShaderNodeEmission", "ShaderNodeOutputMaterial"),
            look_range=0.0, look_step=0.0):
    return {"name": name, "diffuse": list(diffuse),
            "node_types": list(nodes), "look_range": look_range,
            "look_step": look_step}


def known_bad():
    plants = [
        # (name, type, drawn, record, expected)
        ("Fleet | canoe", "MESH", True,
         {"materials": [mat_rec("Material", (0.8, 0.8, 0.8, 1.0),
                                 ("ShaderNodeBsdfPrincipled",
                                  "ShaderNodeOutputMaterial"))],
          "obj_range": 0.0, "obj_step": 0.0}, "FAIL-DEFAULT"),
        ("fleet | canoe", "MESH", True,
         {"materials": [mat_rec("Hull paint", (0.8, 0.8, 0.8, 1.0),
                                 ("ShaderNodeBsdfPrincipled",
                                  "ShaderNodeOutputMaterial"))],
          "obj_range": 0.0, "obj_step": 0.0}, "FAIL-DEFAULT"),
        ("Prop | mug", "MESH", True,
         {"materials": [mat_rec("Glaze")], "obj_range": 0.9,
          "obj_step": 0.9}, "FAIL-JUMP"),
        ("Prop | mug", "MESH", True,
         {"materials": [mat_rec("Glaze", look_range=0.9,
                                 look_step=0.9)],
          "obj_range": 0.0, "obj_step": 0.0}, "FAIL-JUMP"),
        ("Prop | mug", "MESH", True,
         {"materials": [], "obj_range": 0.0, "obj_step": 0.0},
         "FAIL-NO-MATERIAL"),
        ("Prop | mug", "MESH", True,
         {"materials": [mat_rec(None)], "obj_range": 0.0,
          "obj_step": 0.0}, "FAIL-NO-MATERIAL"),
        ("Prop | mug", "MESH", True,
         {"materials": [mat_rec("Glaze", (float("nan"), 0, 0, 1))],
          "obj_range": 0.0, "obj_step": 0.0}, "NONFINITE"),
        ("Prop | mug", "MESH", True,
         {"materials": [mat_rec("Glaze", look_range=0.5,
                                 look_step=0.01)],
          "obj_range": 0.0, "obj_step": 0.0}, "ANIMATED-OTHER"),
        ("Map | canoe | edge", "MESH", True,
         {"materials": [mat_rec("Map | canoe | edge", look_range=0.5,
                                 look_step=0.01)],
          "obj_range": 0.0, "obj_step": 0.0},
         "PASS-ANIMATED-DECLARED"),
        ("CRT | phosphor", "MESH", True,
         {"materials": [mat_rec("CRT | phosphor", (0.8, 0.8, 0.8, 1.0))],
          "obj_range": 0.0, "obj_step": 0.0}, "GREY-DIFFUSE-NAMED"),
        ("Prop | mug", "MESH", True,
         {"materials": [mat_rec("Glaze")], "obj_range": 0.0,
          "obj_step": 0.0}, "PASS"),
        ("Rig | mug", "EMPTY", True, None, "near-miss"),
        ("Prop | mug", "MESH", False, None, "never-drawn"),
    ]
    bad = 0
    for name, typ, drawn, rec, want in plants:
        role, _ = classify(name, typ, drawn)
        got = judge(rec) if role == "judged" else role
        ok = got == want
        bad += not ok
        print("PLANT %-18s %-6s drawn=%s -> %-24s want %s %s"
              % (name, typ, drawn, got, want, "ok" if ok else "WRONG"))
    # divergent duplicate copies refuse by name
    copies = [mat_rec("Speed grid | Grid", (0.02, 0.13, 0.12, 1.0)),
              mat_rec("Speed grid | Grid.001", (0.9, 0.1, 0.1, 1.0))]
    div = divergent(copies)
    print("PLANT divergent copies -> %s want Speed grid | Grid.001 %s"
          % (div, "ok" if div == ["Speed grid | Grid.001"] else "WRONG"))
    bad += div != ["Speed grid | Grid.001"]
    # locked Unit 3 C1 reference: object colour behaviour
    meta = json.load(open(os.path.join(
        PROJ, "unit3-build/dump-gen/gen.json")))
    nf, nk = meta["shapes"]["pres.u8"]
    col = np.asarray(np.memmap(
        os.path.join(PROJ, "unit3-build/dump-gen/gen.col.f32"),
        dtype="<f4", mode="r").reshape(nf, nk, 4), dtype=np.float64)
    pres = np.memmap(os.path.join(PROJ, "unit3-build/dump-gen/gen.pres.u8"),
                     dtype="u1", mode="r").reshape(nf, nk)
    drawn = pres > 0
    alpha = col[:, :, 3][drawn]
    nonfin = int((~np.isfinite(col[drawn])).sum())
    print("U3-REFERENCE frames %d keys %d drawn alpha min %.4f max %.4f "
          "nonfinite %d" % (nf, nk, alpha.min(), alpha.max(), nonfin))
    bad += nonfin != 0
    print("KNOWN-BAD %s" % ("PASS" if bad == 0 else "FAIL %d" % bad))
    return bad


def divergent(copies):
    """Duplicate material copies (.NNN of one base) that disagree with
    the first copy on diffuse or node types, named."""
    if len(copies) < 2:
        return []
    first = copies[0]
    return [m["name"] for m in copies[1:]
            if m["diffuse"] != first["diffuse"]
            or m["node_types"] != first["node_types"]]


def load_u4():
    meta = json.load(open(os.path.join(PROJ, "unit4-build/dump/v3.json")))
    dump = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/dump-v3.json")))
    nf, nk = meta["shapes"]["pres.u8"]
    base = os.path.join(PROJ, "unit4-build/dump/v3")
    mw = np.memmap(base + ".mw.f32", dtype="<f4", mode="r").reshape(
        nf, nk, 3, 4)
    pres = np.memmap(base + ".pres.u8", dtype="u1", mode="r").reshape(nf, nk)
    col = np.asarray(np.memmap(base + ".col.f32", dtype="<f4",
                               mode="r").reshape(nf, nk, 4),
                     dtype=np.float64)
    ch = np.asarray(np.memmap(base + ".ch.f32", dtype="<f4",
                              mode="r").reshape(nf, len(meta["channels"])),
                    dtype=np.float64)
    smax = np.linalg.norm(np.asarray(mw[:, :, :, :3], dtype=np.float64),
                          axis=2).max(axis=2)
    drawn = (pres > 0) & (smax > 1e-3) & (col[:, :, 3] > 0.05)
    look = defaultdict(list)
    for i, c in enumerate(meta["channels"]):
        m = re.match(r'look\|mat\|(.+)\|nodes\["([^"]+)"\]'
                     r'\.inputs\[0\]\.default_value\|(\d)$', c)
        if m:
            look[m.group(1)].append(i)
    return meta, dump, drawn, col, ch, look


def run_u4(csv_path):
    meta, dump, drawn, col, ch, look = load_u4()
    keys, types = meta["keys"], meta["types"]
    objs = {o["name"]: o for o in dump["objects"]}
    mats = dump["materials"]
    # per-material look range/step over all frames (drawn-object
    # restriction applied per object below via frame mask)
    rows, verdicts, roles = [], Counter(), Counter()
    for ki, key in enumerate(keys):
        frames = np.where(drawn[:, ki])[0]
        role, reason = classify(key, types[key], len(frames) > 0)
        roles[role] += 1
        if role != "judged":
            rows.append([key, types[key], len(frames), role, reason,
                         "", "", ""])
            continue
        base_name = re.sub(r"#\d+$", "", key)
        obj = objs.get(base_name)
        if obj is None:
            raise SystemExit("REFUSED by name: drawn key %r has no "
                             "base object" % key)
        mrecs = []
        for mname in obj["materials"]:
            m = mats[mname]
            lr = ls = 0.0
            for ci in look.get(mname, []):
                series = ch[frames, ci]
                lr = max(lr, float(series.max() - series.min()))
                if len(frames) > 1:
                    consec = np.diff(frames) == 1
                    if consec.any():
                        ls = max(ls, float(np.abs(
                            np.diff(series))[consec].max()))
            mrecs.append({"name": mname, "diffuse": m["diffuse"],
                          "node_types": m["nodes"]["types"],
                          "look_range": lr, "look_step": ls})
        c = col[frames, ki]
        obj_range = float((c.max(0) - c.min(0)).max())
        obj_step = 0.0
        if len(frames) > 1:
            consec = np.diff(frames) == 1
            if consec.any():
                obj_step = float(np.abs(np.diff(c, axis=0))[consec].max())
        verdict = judge({"materials": mrecs, "obj_range": obj_range,
                         "obj_step": obj_step})
        verdicts[verdict] += 1
        rows.append([key, types[key], len(frames), role, verdict,
                     ";".join(m["name"] for m in mrecs),
                     "%.4f" % obj_range,
                     "%.4f" % max([m["look_range"] for m in mrecs],
                                  default=0.0)])
    # duplicate material copies
    bases = defaultdict(list)
    for mname, m in mats.items():
        bases[re.sub(r"\.\d+$", "", mname)].append(
            {"name": mname, "diffuse": m["diffuse"],
             "node_types": m["nodes"]["types"]})
    dup_bases = {b: v for b, v in bases.items() if len(v) > 1}
    div = [n for v in dup_bases.values() for n in divergent(
        sorted(v, key=lambda m: m["name"]))]
    # look series agreement inside the duplicate family
    series_div = []
    for b, v in dup_bases.items():
        names = sorted(m["name"] for m in v)
        ref = [ch[:, i] for i in look.get(names[0], [])]
        for n in names[1:]:
            mine = [ch[:, i] for i in look.get(n, [])]
            if len(mine) != len(ref) or any(
                    not np.array_equal(a, bb)
                    for a, bb in zip(ref, mine)):
                series_div.append(n)
    animated_mats = [m for m in look
                     if max(ch[:, i].max() - ch[:, i].min()
                            for i in look[m]) > EPS]
    fams = Counter(look_family(m) for m in animated_mats)
    users = Counter(m["users"] for m in mats.values())
    print("census keys %d judged %d near-miss %d never-drawn %d sum %d "
          "named-unjudged %d"
          % (len(keys), roles["judged"], roles["near-miss"],
             roles["never-drawn"], sum(roles.values()),
             roles["near-miss"] + roles["never-drawn"]))
    print("verdicts %s" % dict(sorted(verdicts.items())))
    print("materials %d local %d linked %d emission %d blend %s"
          % (len(mats),
             sum(m["lib"] == "local" for m in mats.values()),
             sum(m["lib"] != "local" for m in mats.values()),
             sum("ShaderNodeEmission" in m["nodes"]["types"]
                 for m in mats.values()),
             dict(Counter(m["blend"] for m in mats.values()))))
    print("material users single %d shared %d max %d"
          % (users[1], sum(v for u, v in users.items() if u > 1),
             max(users)))
    print("look materials %d animated %d static %d families %s"
          % (len(look), len(animated_mats),
             len(look) - len(animated_mats), dict(sorted(fams.items()))))
    print("duplicate material bases %d members %d divergent %d %s "
          "series-divergent %d %s"
          % (len(dup_bases), sum(len(v) for v in dup_bases.values()),
             len(div), div, len(series_div), series_div))
    grey = [m for m, v in mats.items()
            if all(abs(c - DEFAULT_GREY) < 1e-6
                   for c in v["diffuse"][:3])]
    print("grey-diffuse materials %d %s" % (len(grey), sorted(grey)))
    print("diffuse alpha below 1: %d"
          % sum(m["diffuse"][3] < 0.999 for m in mats.values()))
    by_type = Counter((r[1], r[4]) for r in rows if r[3] == "judged")
    print("judged by type %s" % dict(sorted(by_type.items())))
    print("grey-diffuse keys %s"
          % [r[0] for r in rows if r[4] == "GREY-DIFFUSE-NAMED"])
    anim = [r for r in rows if r[4] == "PASS-ANIMATED-DECLARED"]
    print("animated-declared keys %d by material family %s"
          % (len(anim), dict(sorted(Counter(
              r[5].split(" |")[0] for r in anim).items()))))
    with open(csv_path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["key", "type", "drawn_frames", "role",
                    "verdict_or_reason", "materials", "obj_range",
                    "look_range"])
        w.writerows(rows)
    print("csv %s rows %d" % (csv_path, len(rows)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    ap.add_argument("--csv", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "materials.csv"))
    a = ap.parse_args()
    if a.known_bad:
        raise SystemExit(known_bad())
    if a.u4:
        run_u4(a.csv)
