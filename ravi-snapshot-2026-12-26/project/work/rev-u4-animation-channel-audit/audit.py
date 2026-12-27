#!/usr/bin/env python3
"""Unit 4 animation-channel audit (read-only prep).

Census universes, none keyword-bound:
(1) every fcurve in every anim block of dump-v3.json (objects,
    object data, material node trees, scene compositor), found by
    walking the inventory for dicts carrying "fcurves";
(2) every evaluated channel in v3.json "channels" (ch.f32), with
    the dump's unreadable channels named and never read;
(3) every action in dump-v3.json "actions" vs anim-block refs.
Drawn = pres>0 and max world basis norm > 1e-3 (story-order
definition); a material channel's drawn frames are the max over
its user objects; EMPTY owners are named rigs in the CSV.
Judge: finite key values (vmin/vmax/v_first/v_last), span and
intervals inside the unit range, interpolation in the declared
vocabulary with hide/visible paths CONSTANT, no fcurve modifiers
undeclared, owner drawn (else ORPHAN-NEVER-DRAWN), constant-but-
keyed named (vmin == vmax), non-constant BEZIER on scale or on a
colour alpha component named BEZIER-SCALE-ALPHA (overshoot is
proved on evaluated data: drawn negative-determinant frames and
object-colour alpha outside range, printed by --u4).
Named limits: the dump stores fcurve summaries, not key handles,
so bezier overshoot between keys is judged on evaluated world
matrices/alpha, not on handles; vmin/vmax are key-value extrema.
  audit.py --known-bad  plants through classify()+judge(), locked
                        Unit 3 GEN evaluated channels + Unit 3
                        source fcurves as reference
  audit.py --u4         censuses + channels.csv + evaluated.csv
"""
import argparse, csv, json, math, os, re
from collections import Counter, defaultdict
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
INTERP_OK = {"CONSTANT", "LINEAR", "BEZIER"}
PATH_OK = re.compile(
    r"^(location|rotation_euler|scale|delta_location|delta_scale|"
    r"hide_render|hide_viewport|visible_shadow|"
    r"dof\.(aperture_fstop|focus_distance)|"
    r'nodes\["[^"]+"\]\.inputs\[\d+\]\.default_value)$')
HIDE_PATHS = {"hide_render", "hide_viewport", "visible_shadow"}
SCALE_PATHS = {"scale", "delta_scale"}


def classify(row):
    """Anchored kind+path classification. Synonym/unknown paths
    land near-miss (named, still judged), never skipped."""
    if row.get("kind") not in ("object", "data", "material",
                               "scene"):
        return "near-miss"
    if not isinstance(row.get("path"), str) or \
            not PATH_OK.match(row["path"]):
        return "near-miss"
    if row["kind"] == "object" and row.get("owner_type") == "EMPTY":
        return "rig"
    return row["kind"]


def judge(row, cls, frame_lo=1, frame_hi=1962):
    """Returns (verdict, flags, reasons). Every flag is counted
    beside the verdict, so composition is never masked."""
    flags, reasons = [], []
    vals = [row.get(k) for k in ("vmin", "vmax", "v_first",
                                 "v_last")]
    if any(isinstance(v, bool) or not isinstance(v, (int, float))
           or not math.isfinite(v) for v in vals):
        flags.append("NONFINITE")
        reasons.append("key values %r" % (vals,))
    span, nkeys = row.get("span"), row.get("nkeys")
    intervals = row.get("intervals") or []
    if not (isinstance(span, (list, tuple)) and len(span) == 2
            and all(isinstance(s, (int, float))
                    and not isinstance(s, bool)
                    and math.isfinite(s) for s in span)
            and frame_lo <= span[0] <= span[1] <= frame_hi) \
            or not (isinstance(nkeys, int) and nkeys >= 1) \
            or any(not (frame_lo <= a <= b <= frame_hi)
                   for a, b in intervals):
        flags.append("FAIL-SPAN")
        reasons.append("span %r nkeys %r intervals %r"
                       % (span, nkeys, intervals))
    interp = row.get("interp")
    if not (isinstance(interp, (list, tuple)) and interp
            and all(i in INTERP_OK for i in interp)):
        flags.append("FAIL-INTERP")
        reasons.append("interp %r outside declared vocabulary"
                       % (interp,))
    elif row.get("path") in HIDE_PATHS and \
            set(interp) != {"CONSTANT"}:
        flags.append("FAIL-INTERP")
        reasons.append("hide/visible path interp %r not CONSTANT"
                       % (interp,))
    if row.get("mods"):
        flags.append("FAIL-INTERP")
        reasons.append("fcurve modifiers undeclared %r"
                       % (row["mods"],))
    if row.get("drawn_frames") == 0:
        flags.append("ORPHAN-NEVER-DRAWN")
        reasons.append("owner never drawn")
    constant = "NONFINITE" not in flags and vals[0] == vals[1]
    if constant:
        flags.append("CONSTANT-KEYED")
        reasons.append("vmin == vmax == %r over %r keys"
                       % (vals[0], nkeys))
    alpha = (row.get("path", "").endswith("default_value")
             and row.get("idx") == 3) or \
        any(w in str(row.get("path", "")).lower()
            for w in ("alpha", "opacity"))
    if not constant and isinstance(interp, (list, tuple)) \
            and "BEZIER" in interp \
            and (row.get("path") in SCALE_PATHS or alpha):
        flags.append("BEZIER-SCALE-ALPHA")
        reasons.append("non-constant BEZIER on %s"
                       % ("alpha" if alpha else "scale"))
    for verdict in ("NONFINITE", "FAIL-SPAN", "FAIL-INTERP",
                    "ORPHAN-NEVER-DRAWN", "CONSTANT-KEYED",
                    "BEZIER-SCALE-ALPHA"):
        if verdict in flags:
            return verdict, flags, reasons
    if cls == "near-miss":
        return "NEAR-MISS", flags, reasons + ["path/kind unmatched"]
    return "PASS", flags, reasons


def anim_blocks(inv):
    """Every anim block in the inventory, owner-resolved.
    Returns (kind, owner, owner_type, anim)."""
    out = []
    for o in inv["objects"]:
        if o.get("anim"):
            out.append(("object", o["name"], o["type"], o["anim"]))
        data = o.get("data")
        if isinstance(data, dict) and data.get("anim"):
            out.append(("data", o["name"], o["type"], data["anim"]))
    for name, m in inv["materials"].items():
        if m.get("anim"):
            out.append(("material", name, "MATERIAL", m["anim"]))
        nodes = m.get("nodes") or {}
        if nodes.get("anim"):
            out.append(("material", name, "MATERIAL",
                        nodes["anim"]))
    scene = inv.get("scene") or {}
    if scene.get("anim"):
        out.append(("scene", scene.get("name", "scene"), "SCENE",
                    scene["anim"]))
    comp = scene.get("compositor_nodes") or {}
    if comp.get("anim"):
        out.append(("scene", "compositor", "SCENE", comp["anim"]))
    world = inv.get("world") or {}
    if isinstance(world, dict) and world.get("anim"):
        out.append(("scene", "world", "SCENE", world["anim"]))
    return out


def drawn_map(dump_dir, prefix):
    meta = json.load(open(os.path.join(dump_dir, prefix + ".json")))
    keys, nf = meta["keys"], meta["n_frames"]
    nk = len(keys)
    mw = np.memmap(os.path.join(dump_dir, prefix + ".mw.f32"),
                   dtype="<f4", mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dump_dir, prefix + ".pres.u8"),
                     dtype="u1", mode="r").reshape(nf, nk)
    drawn = {}
    for i, k in enumerate(keys):
        m = np.asarray(mw[:, i], dtype=np.float64)
        smax = np.linalg.norm(m[:, :, :3], axis=2).max(axis=1)
        drawn[k] = int(((np.asarray(pres[:, i]) > 0)
                        & (smax > 1e-3)).sum())
    return meta, drawn, mw, pres


def fcurve_rows(inv, drawn):
    users = defaultdict(list)
    for o in inv["objects"]:
        for mat in o.get("materials") or []:
            if mat:
                users[mat].append(o["name"])
    rows = []
    for kind, owner, otype, anim in anim_blocks(inv):
        if kind in ("object", "data"):
            df = drawn.get(owner, 0)
            nusers = 1
        elif kind == "material":
            us = users.get(owner, [])
            df = max([drawn.get(u, 0) for u in us], default=0)
            nusers = len(us)
        else:
            df, nusers = None, 0
        for f in anim["fcurves"]:
            row = dict(kind=kind, owner=owner, owner_type=otype,
                       action=anim.get("action"), users=nusers,
                       drawn_frames=df, path=f["path"],
                       idx=f["idx"], nkeys=f["nkeys"],
                       span=f["span"], interp=f["interp"],
                       mods=f["mods"], intervals=f["intervals"],
                       vmin=f["vmin"], vmax=f["vmax"],
                       v_first=f["v_first"], v_last=f["v_last"])
            row["cls"] = classify(row)
            row["verdict"], row["flags"], row["reasons"] = \
                judge(row, row["cls"],
                      inv["frames"][0], inv["frames"][1])
            rows.append(row)
    return rows


def base_row(**kw):
    row = dict(kind="object", owner="Fleet | canoe",
               owner_type="MESH", drawn_frames=100, path="scale",
               idx=0, nkeys=4, span=[10, 40], interp=["BEZIER"],
               mods=[], intervals=[[10, 40]], vmin=0.03, vmax=1.0,
               v_first=0.03, v_last=1.0)
    row.update(kw)
    return row


def known_bad():
    plants = [
        ("reference scale bezier named", base_row(),
         "object", "BEZIER-SCALE-ALPHA"),
        ("reference location pass",
         base_row(path="location", interp=["LINEAR"]),
         "object", "PASS"),
        ("reference rig pass",
         base_row(owner="B037 | Lift", owner_type="EMPTY",
                  path="location", interp=["LINEAR"]),
         "rig", "PASS"),
        ("reference hide constant pass",
         base_row(path="hide_render", interp=["CONSTANT"],
                  vmin=0.0, vmax=1.0, v_first=1.0, v_last=0.0),
         "object", "PASS"),
        ("planted NaN key", base_row(vmax=float("nan")),
         "object", "NONFINITE"),
        ("planted inf key", base_row(v_first=float("inf")),
         "object", "NONFINITE"),
        ("planted string value", base_row(vmin="0.03"),
         "object", "NONFINITE"),
        ("planted bool value", base_row(vmin=True),
         "object", "NONFINITE"),
        ("planted orphan never-drawn",
         base_row(drawn_frames=0, path="location",
                  interp=["LINEAR"]),
         "object", "ORPHAN-NEVER-DRAWN"),
        ("planted constant-keyed",
         base_row(path="location", interp=["LINEAR"],
                  vmin=1.0, vmax=1.0, v_first=1.0, v_last=1.0,
                  nkeys=90),
         "object", "CONSTANT-KEYED"),
        ("planted bezier alpha",
         base_row(kind="material", owner="Map | canoe | ink",
                  owner_type="MATERIAL",
                  path='nodes["Body"].inputs[0].default_value',
                  idx=3, vmin=0.0, vmax=1.0, v_first=0.0,
                  v_last=1.0),
         "material", "BEZIER-SCALE-ALPHA"),
        ("planted span out of range", base_row(span=[10, 3000]),
         "object", "FAIL-SPAN"),
        ("planted unknown interp", base_row(interp=["BOUNCE"]),
         "object", "FAIL-INTERP"),
        ("planted empty interp", base_row(interp=[]),
         "object", "FAIL-INTERP"),
        ("planted hide bezier",
         base_row(path="hide_render", vmin=0.0, vmax=1.0,
                  v_first=1.0, v_last=0.0),
         "object", "FAIL-INTERP"),
        ("planted modifier undeclared", base_row(mods=["CYCLES"]),
         "object", "FAIL-INTERP"),
        ("planted synonym path",
         base_row(path="position", interp=["LINEAR"]),
         "near-miss", "NEAR-MISS"),
        ("planted synonym alpha path",
         base_row(path="opacity", vmin=0.0, vmax=1.0,
                  v_first=0.0, v_last=1.0),
         "near-miss", "BEZIER-SCALE-ALPHA"),
        ("extra member judged",
         base_row(owner="Fleet | canoe#2", path="location",
                  interp=["LINEAR"]),
         "object", "PASS"),
    ]
    bad = 0
    for label, row, want_cls, want in plants:
        cls = classify(row)
        verdict, flags, _ = judge(row, cls)
        ok = cls == want_cls and verdict == want
        bad += not ok
        print("%s %s: class %s verdict %s flags %s want %s/%s"
              % ("PASS" if ok else "FAIL", label, cls, verdict,
                 flags, want_cls, want))
    # locked Unit 3 GEN evaluated channels: finite, none unreadable
    gen_dir = os.path.join(PROJ, "unit3-build/dump-gen")
    meta = json.load(open(os.path.join(gen_dir, "gen.json")))
    ch = np.memmap(os.path.join(gen_dir, "gen.ch.f32"),
                   dtype="<f4", mode="r").reshape(
                       meta["n_frames"], len(meta["channels"]))
    finite = int(np.isfinite(np.asarray(ch)).all(axis=0).sum())
    print("reference locked Unit 3 GEN evaluated channels",
          len(meta["channels"]), "finite", finite,
          "nonfinite named", len(meta["channels"]) - finite,
          "unreadable", len(meta["unreadable"]),
          "frames", meta["n_frames"])
    # Unit 3 source fcurves through the same judge (comparison)
    inv3 = json.load(open(os.path.join(
        PROJ, "unit3-build/dump/dump-v6.json")))
    _, drawn3, _, _ = drawn_map(
        os.path.join(PROJ, "unit3-build/dump"), "v6")
    rows3 = fcurve_rows(inv3, drawn3)
    print("reference Unit 3 source fcurves", len(rows3),
          "verdicts", dict(Counter(r["verdict"] for r in rows3)))
    hard = [r for r in rows3 if r["verdict"] in
            ("NONFINITE", "FAIL-SPAN", "FAIL-INTERP",
             "ORPHAN-NEVER-DRAWN")]
    print("reference Unit 3 hard failures", len(hard))
    if hard:
        bad += 1
        print("FAIL reference Unit 3 channels hard-fail", hard[:3])
    print("known-bad plants", len(plants), "failures", bad)
    if bad:
        raise SystemExit("KNOWN-BAD FAIL %d" % bad)
    print("KNOWN-BAD PASS")


def eval_kind(name):
    if name.startswith("look|mat|"):
        return "look"
    tail = name.rsplit("|", 1)[-1]
    if tail in ("body_hash", "bevel_start", "bevel_end"):
        return tail
    if tail in ("n", "cx", "cy", "cz", "ex", "ey", "ez"):
        return "geo"
    if name.startswith("camera|"):
        return "camera"
    if tail in ("energy", "color0", "color1", "color2"):
        return "light"
    if "|sk|" in name:
        return "shape-key"
    if "|geo|" in name:
        return "geo"
    return "near-miss"


def u4(out_csv, eval_csv):
    dump = os.path.join(PROJ, "unit4-build/dump")
    inv = json.load(open(os.path.join(dump, "dump-v3.json")))
    meta, drawn, mw, pres = drawn_map(dump, "v3")
    rows = fcurve_rows(inv, drawn)
    blocks = anim_blocks(inv)
    print("anim blocks", len(blocks), "by kind",
          dict(Counter(b[0] for b in blocks)))
    print("census fcurves", len(rows), "judged", len(rows),
          "named unjudged", 0, "sum check", len(rows))
    print("classes", dict(Counter(r["cls"] for r in rows)))
    print("verdicts", dict(Counter(r["verdict"] for r in rows)))
    print("flags", dict(Counter(f for r in rows
                                for f in r["flags"])))
    print("paths", dict(Counter(r["path"] for r in rows)))
    print("interp", dict(Counter(tuple(r["interp"])
                                 for r in rows)))
    print("keys total", sum(r["nkeys"] for r in rows),
          "span min", min(r["span"][0] for r in rows),
          "span max", max(r["span"][1] for r in rows),
          "unit frames", meta["frames"])
    const = [r for r in rows if "CONSTANT-KEYED" in r["flags"]]
    print("constant-keyed by path",
          dict(Counter(r["path"] for r in const)))
    print("constant-keyed keys total",
          sum(r["nkeys"] for r in const))
    alpha_const = [r for r in const if r["idx"] == 3
                   and r["path"].endswith("default_value")]
    print("constant alpha-component fcurves", len(alpha_const))
    orphan = [r for r in rows
              if "ORPHAN-NEVER-DRAWN" in r["flags"]]
    print("orphan never-drawn owners",
          len({r["owner"] for r in orphan}),
          "by owner type",
          dict(Counter(r["owner_type"] for r in orphan)))
    print("orphan owner names",
          sorted({r["owner"] for r in orphan}))
    bez = [r for r in rows if "BEZIER-SCALE-ALPHA" in r["flags"]]
    print("bezier scale/alpha by path",
          dict(Counter(r["path"] for r in bez)))
    # actions census
    refs = [b[3].get("action") for b in blocks]
    acts = [a[0] for a in inv["actions"]]
    print("census actions", len(acts), "referenced once",
          sum(1 for a in acts if refs.count(a) == 1),
          "unreferenced", len(set(acts) - set(refs)),
          "missing", len(set(refs) - set(acts)),
          "zero-fcurve actions",
          sum(1 for a in inv["actions"] if a[2] == 0))
    # evaluated channels census; unreadable named, never read
    unreadable = set(meta["unreadable"])
    ch = np.memmap(os.path.join(dump, "v3.ch.f32"), dtype="<f4",
                   mode="r").reshape(meta["n_frames"],
                                     len(meta["channels"]))
    erows = []
    for i, name in enumerate(meta["channels"]):
        if name in unreadable:
            erows.append(dict(channel=name, kind=eval_kind(name),
                              verdict="UNREADABLE-NAMED",
                              constant="", finite_frames=""))
            continue
        col = np.asarray(ch[:, i], dtype=np.float64)
        finite = int(np.isfinite(col).sum())
        erows.append(dict(
            channel=name, kind=eval_kind(name),
            verdict="PASS" if finite == len(col) else "NONFINITE",
            constant=bool(np.all(col == col[0])),
            finite_frames=finite))
    print("census evaluated channels", len(erows), "judged",
          sum(1 for r in erows
              if r["verdict"] != "UNREADABLE-NAMED"),
          "named unjudged unreadable", len(unreadable),
          "sum check", len(erows))
    print("evaluated kinds", dict(Counter(r["kind"]
                                          for r in erows)))
    print("evaluated verdicts", dict(Counter(r["verdict"]
                                             for r in erows)))
    print("evaluated constant channels",
          sum(1 for r in erows if r["constant"] is True))
    print("unreadable channel names", sorted(unreadable))
    # bezier overshoot proof on evaluated data
    neg_frames, neg_keys, nonfin_mw = 0, set(), 0
    for i, k in enumerate(meta["keys"]):
        m = np.asarray(mw[:, i, :, :3], dtype=np.float64)
        drawn_i = np.asarray(pres[:, i]) > 0
        if not drawn_i.any():
            continue
        nonfin_mw += int((~np.isfinite(m[drawn_i])).sum())
        det = np.linalg.det(np.where(np.isfinite(m), m, 0.0))
        n = int(((det < 0) & drawn_i
                 & np.isfinite(m).all(axis=(1, 2))).sum())
        neg_frames += n
        if n:
            neg_keys.add(k)
    print("drawn negative-determinant frames", neg_frames,
          "keys", len(neg_keys), sorted(neg_keys))
    print("drawn nonfinite world-matrix cells", nonfin_mw)
    col = np.memmap(os.path.join(dump, "v3.col.f32"), dtype="<f4",
                    mode="r").reshape(meta["n_frames"],
                                      len(meta["keys"]), 4)
    alpha = np.asarray(col[:, :, 3], dtype=np.float64)
    print("object-colour alpha min", float(np.nanmin(alpha)),
          "max", float(np.nanmax(alpha)),
          "outside range", int(((alpha < 0) | (alpha > 1)).sum()),
          "nonfinite", int((~np.isfinite(alpha)).sum()))
    with open(out_csv, "w", newline="") as fh:
        fields = ["kind", "cls", "owner", "owner_type", "action",
                  "users", "drawn_frames", "path", "idx", "nkeys",
                  "span_lo", "span_hi", "interp", "mods", "vmin",
                  "vmax", "verdict", "flags", "reasons"]
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow(dict(
                kind=r["kind"], cls=r["cls"], owner=r["owner"],
                owner_type=r["owner_type"], action=r["action"],
                users=r["users"], drawn_frames=r["drawn_frames"],
                path=r["path"], idx=r["idx"], nkeys=r["nkeys"],
                span_lo=r["span"][0], span_hi=r["span"][1],
                interp="+".join(r["interp"]),
                mods="+".join(r["mods"]), vmin=r["vmin"],
                vmax=r["vmax"], verdict=r["verdict"],
                flags="+".join(r["flags"]),
                reasons="; ".join(r["reasons"])))
    with open(eval_csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(erows[0]))
        w.writeheader()
        w.writerows(erows)
    print("csv rows", len(rows), "evaluated csv rows", len(erows))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    if a.known_bad:
        known_bad()
    if a.u4:
        u4(os.path.join(here, "channels.csv"),
           os.path.join(here, "evaluated.csv"))
