#!/usr/bin/env python3
"""Unit 4 LANGUAGE MODELS sign presence audit (read-only prep).

Standard (Hadi Dec 22 2026; section_zero_standards environment ladder):
the LANGUAGE MODELS sign appears at the back of the workshop in Unit 1
and never disappears in later workshop units. Same set = same sign.

Judge every sign member on every frame of the Unit 4 dump against the
locked Unit 3 GEN reference (dump-gen c01 settled place/scale, sign
text drawn every frame of all six Unit 3 chunk dumps): drawn
(pres>0, basis>1e-3), place within 0.01 u of reference, basis ratio
0.99-1.01, object-colour alpha >= 0.99. Verdicts PASS / ABSENT /
FADED / MOVED / EXTRA (member outside the reference set refuses by
name) / MISSING (reference member not in dump).
Census: every key carrying sign/language/models (substring, any case)
is a judged member or a named near-miss with why; assembly neighbours
on the sign plane (y~4.22) are named too, so a keyword-free member
cannot hide. Known-bad plants go through classify()+judge() together.
  audit.py --known-bad   missing/faded/moved/extra/lowercase plants,
                         locked Unit 3 sign passes
  audit.py --u4          census + members.csv
"""
import argparse, csv, json, os, re, sys
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
PATTERN = r"^(Models \| .*|B007 \| LANGUAGE MODELS(#\d+)?)$"
NEAR_WHY = {
    "Dictionary | Left signatures": "dictionary page ink, not the sign",
    "Dictionary | Right signatures": "dictionary page ink, not the sign",
    "Language | glow on bezel": "CRT bezel glow rig, not the sign",
    "Model | speedboat": "boat model rig, not the sign",
    "Model | houseboat": "boat model rig, not the sign",
    "B007 | On the back bench": "bench caption text on the sign plane, not sign member",
    "Set rest | Back bench sign": "sign parent rig (Unit 3), named not judged",
}

def classify(keys):
    """Anchored case-insensitive member pattern; broad substring census."""
    rx = re.compile(PATTERN, re.I)
    members = [k for k in keys if rx.match(k)]
    broad = [k for k in keys if re.search(r"sign|language|model", k, re.I)]
    near = [k for k in broad if k not in members]
    return members, near

def load_dump(dumpdir, stem):
    meta = json.load(open(os.path.join(dumpdir, stem + ".json")))
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(dumpdir, stem + ".mw.f32"), dtype="<f4",
                   mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dumpdir, stem + ".pres.u8"), dtype="u1",
                     mode="r").reshape(nf, nk)
    col = np.memmap(os.path.join(dumpdir, stem + ".col.f32"), dtype="<f4",
                    mode="r").reshape(nf, nk, 4)
    return meta, mw, pres, col

def member_stats(name, keys, mw, pres, col):
    k = keys.index(name)
    m = np.asarray(mw[:, k], dtype=np.float64)
    axes = np.linalg.norm(m[:, :, :3], axis=1)
    basis = axes.max(axis=1)
    present = np.asarray(pres[:, k]) > 0
    drawn = present & np.isfinite(basis) & (basis > 1e-3)
    pos = m[:, :, 3]
    alpha = np.asarray(col[:, k, 3], dtype=np.float64)
    return {"name": name, "frames": len(drawn), "drawn": int(drawn.sum()),
            "nonfinite": int((present & ~np.isfinite(basis)).sum()),
            "basis_min": float(axes[drawn].min()) if drawn.any() else 0.0,
            "basis_max": float(axes[drawn].max()) if drawn.any() else 0.0,
            "axes_lo": axes[drawn].min(axis=0) if drawn.any() else np.zeros(3),
            "axes_hi": axes[drawn].max(axis=0) if drawn.any() else np.zeros(3),
            "pos": pos[drawn][0] if drawn.any() else pos[0],
            "pos_range": float(np.ptp(pos[drawn], axis=0).max()) if drawn.any() else 0.0,
            "alpha_min": float(alpha[drawn].min()) if drawn.any() else 0.0}

def judge(stats, ref):
    """ref: {name: (pos array, basis)} from locked Unit 3 GEN."""
    if stats["name"] not in ref:
        return "EXTRA"
    if stats["drawn"] < stats["frames"]:
        return "ABSENT"
    rpos, rbasis = ref[stats["name"]]
    if np.linalg.norm(stats["pos"] - rpos) > 0.01 or stats["pos_range"] > 0.01:
        return "MOVED"
    if (stats["axes_lo"] < 0.99 * rbasis).any() or (stats["axes_hi"] > 1.01 * rbasis).any():
        return "FADED"
    if stats["alpha_min"] < 0.99:
        return "FADED"
    return "PASS"

def reference():
    meta, mw, pres, col = load_dump(os.path.join(PROJ, "unit3-build/dump-gen"), "gen")
    members, _ = classify(meta["keys"])
    ref = {}
    for name in members:
        s = member_stats(name, meta["keys"], mw, pres, col)
        ref[name] = (s["pos"], s["axes_hi"])
    return meta, ref, members

def known_bad():
    meta, ref, ref_members = reference()
    # locked Unit 3 sign passes through classify+judge
    _, mw, pres, col = load_dump(os.path.join(PROJ, "unit3-build/dump-gen"), "gen")
    ok = True
    for name in ref_members:
        v = judge(member_stats(name, meta["keys"], mw, pres, col), ref)
        print("reference %s %s" % (name, v)); ok &= v == "PASS"
    # sign text drawn every frame of all six locked Unit 3 chunk dumps
    for d in ["dump-gen", "dump-gen-c02", "dump-gen-c03", "dump-gen-c04",
              "dump-gen-c05", "dump-gen-c06"]:
        m3, mw3, pres3, col3 = load_dump(os.path.join(PROJ, "unit3-build", d), "gen")
        s = member_stats("B007 | LANGUAGE MODELS", m3["keys"], mw3, pres3, col3)
        print("u3 %s frames %d sign text drawn %d" % (d, s["frames"], s["drawn"]))
        ok &= s["drawn"] == s["frames"]
    # synthetic plants through classify+judge together
    keys = ref_members + ["Models | body#2", "models | inset.001",
                          "Dictionary | Left signatures"]
    nf, nk = 60, len(keys)
    mw = np.zeros((nf, nk, 3, 4)); pres = np.ones((nf, nk), dtype=np.uint8)
    col = np.ones((nf, nk, 4))
    for name in ref_members:
        k = keys.index(name); pos, basis = ref[name]
        mw[:, k, 0, 0], mw[:, k, 1, 1], mw[:, k, 2, 2] = basis
        mw[:, k, :, 3] = pos
    pres[30:, keys.index("Models | body")] = 0            # missing half
    col[:, keys.index("Models | inset"), 3] = 0.4          # faded alpha
    mw[:, keys.index("Models | base"), 0, 3] += 0.5        # moved
    mw[:, keys.index("Models | brass pin"), 0, 0] *= 0.5   # shrunk basis
    for extra in ["Models | body#2", "models | inset.001"]:
        k = keys.index(extra)
        mw[:, k, 0, 0] = mw[:, k, 1, 1] = mw[:, k, 2, 2] = 1.0
    members, near = classify(keys)
    want = {"Models | body": "ABSENT", "Models | inset": "FADED",
            "Models | base": "MOVED", "Models | brass pin": "FADED",
            "Models | body#2": "EXTRA", "models | inset.001": "EXTRA"}
    for name in members:
        v = judge(member_stats(name, keys, mw, pres, col), ref)
        print("plant %s %s want %s" % (name, v, want.get(name, "PASS")))
        ok &= v == want.get(name, "PASS")
    print("plant near-miss named", near)
    ok &= near == ["Dictionary | Left signatures"]
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1

def run_u4():
    _, ref, ref_members = reference()
    meta, mw, pres, col = load_dump(os.path.join(PROJ, "unit4-build/dump"), "v3")
    keys = meta["keys"]
    members, near = classify(keys)
    # assembly neighbours on the sign plane, keyword or not
    pos0 = np.asarray(mw[0, :, :, 3], dtype=np.float64)
    plane = [keys[i] for i in range(len(keys))
             if abs(pos0[i, 1] - 4.22) < 0.3 and abs(pos0[i, 0]) < 2.5
             and pos0[i, 2] > 0.3 and keys[i] not in members]
    rows = []
    for name in members:
        s = member_stats(name, keys, mw, pres, col)
        rpos, rbasis = ref.get(name, (np.zeros(3), np.ones(3)))
        rows.append({**{k: s[k] for k in ("name", "frames", "drawn", "nonfinite",
                                          "basis_min", "basis_max", "pos_range",
                                          "alpha_min")},
                     "type": meta["types"].get(name), "verdict": judge(s, ref),
                     "pos": " ".join("%.3f" % x for x in s["pos"]),
                     "ref_pos": " ".join("%.3f" % x for x in rpos),
                     "pos_dev": float(np.linalg.norm(s["pos"] - rpos)),
                     "ref_basis": " ".join("%.4f" % x for x in rbasis)})
    missing = [n for n in ref_members if n not in members]
    from collections import Counter
    verdicts = Counter(r["verdict"] for r in rows)
    print("census keys %d members %d near-miss %d plane-neighbours %d missing %d frames %d"
          % (len(keys), len(members), len(near), len(plane), len(missing),
             rows[0]["frames"] if rows else 0))
    print("verdicts", dict(sorted(verdicts.items())))
    for r in rows:
        print("member %s drawn %d/%d basis %.4f..%.4f pos %s ref %s dev %.3f alpha %.3f %s"
              % (r["name"], r["drawn"], r["frames"], r["basis_min"], r["basis_max"],
                 r["pos"], r["ref_pos"], r["pos_dev"], r["alpha_min"], r["verdict"]))
    for n in near:
        print("near-miss %s -- %s" % (n, NEAR_WHY.get(n, "UNNAMED WHY")))
    for n in plane:
        print("plane-neighbour %s -- %s" % (n, NEAR_WHY.get(n, "UNNAMED WHY")))
    for n in missing:
        print("missing reference member %s" % n)
    unnamed = [n for n in near + plane if n not in NEAR_WHY]
    print("unnamed near-miss/neighbour %d" % len(unnamed))
    print("census arithmetic source %d = judged %d + named %d"
          % (len(members) + len(near) + len(plane), len(members),
             len(near) + len(plane)))
    with open(os.path.join(OUT, "members.csv"), "w", newline="") as fh:
        fields = [f for f in rows[0] if f not in ("axes_lo", "axes_hi")]
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows({f: r[f] for f in fields} for r in rows)
    print("members.csv rows %d" % len(rows))
    return 1 if unnamed else 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    sys.exit(known_bad() if a.known_bad else run_u4())
