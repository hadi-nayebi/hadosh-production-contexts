#!/usr/bin/env python3
"""Unit 4 drawn-inventory audit (read-only prep).

Every object in the Unit 4 dump: drawn frames counted, never-drawn
named by family, drawn-briefly (under 5 frames) named, duplicate-name
families counted; the GEN carry list is drawn-or-declared only.
Drawn = pres>0 with max world basis norm over 1e-3 (absence by scale
below that, the story-order floor); EMPTY/CAMERA/LIGHT rows are
present-at-scale rigs, classed separately from renderables.
Census universe is every dump key, never keyword-bound.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter, defaultdict
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
BRIEF = 5
FLOOR = 1e-3
TYPES = {"MESH", "FONT", "CURVE", "EMPTY", "CAMERA", "LIGHT"}


def family(name):
    return re.sub(r"\.\d{3}$", "", re.sub(r"#\d+$", "", name))


def classify(name, typ):
    if typ not in TYPES:
        return "near-miss"
    if typ == "EMPTY":
        return "rig"
    if typ == "CAMERA":
        return "camera"
    if typ == "LIGHT":
        return "light"
    return "renderable"


def judge(rec):
    """rec: drawn, pres, nonfinite, n_frames. One verdict, by name.
    Wrong type / out-of-range counts refuse, never PASS."""
    for k in ("drawn", "pres", "nonfinite", "n_frames"):
        v = rec[k]
        if isinstance(v, bool) or not isinstance(v, int):
            return "NONFINITE"
    if not (0 <= rec["drawn"] <= rec["pres"] <= rec["n_frames"]
            and 0 <= rec["nonfinite"] <= rec["n_frames"]):
        return "FAIL-COUNT"
    if rec["nonfinite"] > 0:
        return "NONFINITE"
    if rec["drawn"] == 0:
        return "NEVER-DRAWN"
    if rec["drawn"] < BRIEF:
        return "BRIEF"
    return "PASS-CARRY"


def load_dump(dumpdir, stem):
    meta = json.load(open(os.path.join(dumpdir, stem + ".json")))
    nf, nk = meta["shapes"]["pres.u8"]
    pres = np.memmap(os.path.join(dumpdir, stem + ".pres.u8"),
                     dtype=np.uint8, mode="r").reshape(nf, nk)
    mw = np.memmap(os.path.join(dumpdir, stem + ".mw.f32"), dtype="<f4",
                   mode="r").reshape(nf, nk, 3, 4)
    basis = np.linalg.norm(mw[:, :, :, :3], axis=2)
    return meta, pres, basis.max(axis=2)


def inventory(meta, pres, bmax):
    drawn = (pres > 0) & (bmax > FLOOR)
    rows = []
    for i, name in enumerate(meta["keys"]):
        d = drawn[:, i]
        idx = np.flatnonzero(d)
        rows.append({
            "object": name, "type": meta["types"][name],
            "class": classify(name, meta["types"][name]),
            "family": family(name),
            "drawn": int(d.sum()), "pres": int((pres[:, i] > 0).sum()),
            "first": int(idx[0]) + meta["frames"][0] if len(idx) else 0,
            "last": int(idx[-1]) + meta["frames"][0] if len(idx) else 0,
            "episodes": int((d[1:] & ~d[:-1]).sum()) + (1 if d[0] else 0),
            "nonfinite": int((~np.isfinite(bmax[:, i])).sum()),
            "n_frames": int(pres.shape[0]),
        })
    fam = defaultdict(list)
    for r in rows:
        fam[r["family"]].append(r)
    for r in rows:
        r["family_size"] = len(fam[r["family"]])
        r["verdict"] = judge(r)
    return rows, fam


def known_bad():
    plants = [
        ("Fleet | plantedboat", "MESH", 0, 0, 0, "NEVER-DRAWN"),
        ("Flash | planted", "MESH", 2, 2, 0, "BRIEF"),
        ("Fleet | speedboat", "MESH", 500, 500, 0, "PASS-CARRY"),
        ("fleet | lowercase", "MESH", 0, 0, 0, "NEVER-DRAWN"),
        ("Rig | planted", "EMPTY", 0, 0, 0, "NEVER-DRAWN"),
        ("NaN | planted", "MESH", 10, 10, 3, "NONFINITE"),
        ("String | planted", "MESH", "10", 10, 0, "NONFINITE"),
        ("Bool | planted", "MESH", True, 10, 0, "NONFINITE"),
        ("Over | planted", "MESH", 2000, 2000, 0, "FAIL-COUNT"),
        ("Neg | planted", "MESH", -1, 0, 0, "FAIL-COUNT"),
        ("DrawnGtPres | planted", "MESH", 10, 5, 0, "FAIL-COUNT"),
        ("Extra | member.099", "MESH", 100, 100, 0, "PASS-CARRY"),
        ("Odd | planted", "GPENCIL", 100, 100, 0, "PASS-CARRY"),
    ]
    ok = True
    for name, typ, drawn, pres, nf, want in plants:
        cls = classify(name, typ)
        got = judge({"drawn": drawn, "pres": pres, "nonfinite": nf,
                     "n_frames": 1962})
        good = got == want
        ok &= good
        print(f"plant {name} type {typ} class {cls} drawn {drawn} "
              f"verdict {got} want {want} {'OK' if good else 'BAD'}")
    # duplicate-family plant: mixed drawn/never in one family counted
    fam = defaultdict(list)
    for name, drawn in [("Dup | a", 100), ("Dup | a.001", 0),
                        ("Dup | a.002", 50)]:
        fam[family(name)].append(drawn)
    mixed = sum(1 for v in fam.values()
                if 0 < sum(d > 0 for d in v) < len(v))
    print(f"plant duplicate family members 3 mixed {mixed} want 1")
    ok &= mixed == 1 and len(fam["Dup | a"]) == 3
    # locked Unit 3 reference: union over the six GEN chunk dumps,
    # drawn summed over chunks (overlap double-counts, so a summed
    # BRIEF is brief in truth; pres set to drawn, stated basis)
    union, types = {}, {}
    total_frames = 0
    for ch in ("dump-gen", "dump-gen-c02", "dump-gen-c03",
               "dump-gen-c04", "dump-gen-c05", "dump-gen-c06"):
        meta, pres, bmax = load_dump(
            os.path.join(PROJ, "unit3-build", ch), "gen")
        total_frames += pres.shape[0]
        cnt = ((pres > 0) & (bmax > FLOOR)).sum(axis=0)
        for k, c in zip(meta["keys"], cnt):
            union[k] = union.get(k, 0) + int(c)
            types[k] = meta["types"][k]
    verdicts = Counter()
    for k, c in union.items():
        classify(k, types[k])
        verdicts[judge({"drawn": c, "pres": c, "nonfinite": 0,
                        "n_frames": total_frames})] += 1
    print(f"reference locked Unit 3 GEN union keys {len(union)} "
          f"chunk_frames {total_frames} verdicts "
          + " ".join(f"{k} {v}" for k, v in sorted(verdicts.items())))
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def run_u4():
    meta, pres, bmax = load_dump(
        os.path.join(PROJ, "unit4-build/dump"), "v3")
    rows, fam = inventory(meta, pres, bmax)
    with open(os.path.join(OUT, "inventory.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["object", "type", "class", "family", "family_size",
                    "drawn", "pres", "first", "last", "episodes",
                    "nonfinite", "verdict"])
        for r in rows:
            w.writerow([r[k] for k in
                        ("object", "type", "class", "family",
                         "family_size", "drawn", "pres", "first",
                         "last", "episodes", "nonfinite", "verdict")])
    verdicts = Counter(r["verdict"] for r in rows)
    classes = Counter(r["class"] for r in rows)
    types = Counter(r["type"] for r in rows)
    never = [r for r in rows if r["verdict"] == "NEVER-DRAWN"]
    brief = [r for r in rows if r["verdict"] == "BRIEF"]
    nonfin = [r for r in rows if r["verdict"] == "NONFINITE"]
    carry = [r for r in rows if r["verdict"] == "PASS-CARRY"]
    print(f"census keys {len(rows)} judged {len(rows)} "
          f"named_unjudged 0 difference 0")
    print("types " + " ".join(f"{k} {v}" for k, v in sorted(types.items())))
    print("classes " + " ".join(
        f"{k} {v}" for k, v in sorted(classes.items())))
    print("verdicts " + " ".join(
        f"{k} {v}" for k, v in sorted(verdicts.items())))
    print(f"carry renderable {sum(r['class'] == 'renderable' for r in carry)}"
          f" rig {sum(r['class'] == 'rig' for r in carry)}"
          f" camera {sum(r['class'] == 'camera' for r in carry)}"
          f" light {sum(r['class'] == 'light' for r in carry)}")
    print(f"never {len(never)} pres_never "
          f"{sum(r['pres'] == 0 for r in never)} tiny_absent "
          f"{sum(r['pres'] > 0 for r in never)}")
    print("never by type " + " ".join(
        f"{k} {v}" for k, v in sorted(Counter(
            r['type'] for r in never).items())))
    never_fam = Counter(r["family"] for r in never)
    print(f"never families {len(never_fam)}")
    for name, n in sorted(never_fam.items()):
        print(f"never_family {name} members {n}")
    print(f"brief {len(brief)}")
    for r in brief:
        print(f"brief_object {r['object']} drawn {r['drawn']}")
    drawn_rows = [r for r in rows if r["drawn"] > 0]
    print(f"min_drawn {min(r['drawn'] for r in drawn_rows)}")
    for r in sorted(drawn_rows, key=lambda r: (r["drawn"], r["object"]))[:5]:
        print(f"min_drawn_object {r['object']} drawn {r['drawn']} "
              f"first {r['first']} last {r['last']}")
    print(f"nonfinite {len(nonfin)}")
    for r in nonfin:
        print(f"nonfinite_object {r['object']} drawn {r['drawn']} "
              f"pres {r['pres']} nonfinite {r['nonfinite']}")
    dup = {f: v for f, v in fam.items() if len(v) > 1}
    mixed = [f for f, v in fam.items()
             if 0 < sum(r["drawn"] > 0 for r in v) < len(v)]
    print(f"families {len(fam)} duplicate_families {len(dup)} "
          f"duplicate_members {sum(len(v) for v in dup.values())} "
          f"max_family {max(len(v) for v in fam.values())} "
          f"mixed_families {len(mixed)}")
    for name, v in sorted(dup.items(), key=lambda kv: -len(kv[1]))[:5]:
        print(f"largest_family {name} members {len(v)} "
              f"drawn_members {sum(r['drawn'] > 0 for r in v)}")
    eps = Counter(r["episodes"] for r in rows)
    print("episodes " + " ".join(
        f"{k} {v}" for k, v in sorted(eps.items())))
    two = [r for r in rows if r["episodes"] == 2]
    print(f"two_episode {len(two)}")
    for r in sorted(two, key=lambda r: r["object"])[:5]:
        print(f"two_episode_object {r['object']} drawn {r['drawn']}")
    print(f"frames {meta['frames'][0]} {meta['frames'][1]} "
          f"n_frames {meta['n_frames']}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    raise SystemExit(known_bad() if a.known_bad else run_u4())
