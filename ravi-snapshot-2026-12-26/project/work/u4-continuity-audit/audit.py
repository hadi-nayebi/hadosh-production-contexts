#!/usr/bin/env python3
"""Unit 3 -> 4 continuity audit (read-only prep).

Rules (section_zero_standards): the joined film runs one unit into
the next; the workshop and its permanent LANGUAGE MODELS sign stay
the same in the workshop; only the camera moves, objects live in
the world; nothing appears before the story introduces it. The
locked Unit 2 -> 3 join is the reference: every common drawn object
is bit-exact across the join, differences are renamed/new rigs.

Judge, from the dumps only (no Blender):
- census: union of drawn-at-join keys (pres>0, basis max>1e-3,
  finite) on both sides, CAMERA excluded and judged separately by
  active-camera role (camera_key_exact, name may differ); judged =
  common exact-name keys with measured deltas; named unjudged =
  only-before (VANISH) + only-after (APPEAR), every one named in
  the CSV. Arithmetic printed.
- common deltas: position delta, per-row basis ratio (size),
  object-colour delta. CONTINUOUS pos<=0.01 and basis ratio within
  5% every row; else JUMP-POSITION / JUMP-SCALE (both flags kept).
  Thresholds disclosed; reference join is exact 0, so any
  threshold under the smallest live jump separates them.
- families: sign, arrow, card/label, grid, workshop (members.csv
  set), rig/origin, near-miss synonyms, other.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
SIGN = re.compile(r"^(Models \||B007 \| (LANGUAGE MODELS|On the back bench)"
                  r"|Set rest \| Back bench sign)")
ARROW = re.compile(r"^(Shaft|Head|Length|Vector|Arrowhead|Leader"
                   r"|Leader thread)( \||\.|$)|^B035 \| Copper line"
                   r"|^Tether\.[AB] \| ")
CARD = re.compile(r"^(Rim|Glaze|Word|Ink) \| ")
GRID = re.compile(r"^(Grid|Origin grid|Major axis|Hub \||.*division)")
SYN = re.compile(r"sign|arrow|grid|card|label|leader|shaft|head"
                 r"|models|language", re.I)
POS_TOL, SCALE_TOL = 0.01, 0.05


def load_shop():
    shop = set()
    with open(os.path.join(PROJ, "work/u4-workshop-look-audit",
                           "members.csv")) as fh:
        for row in csv.DictReader(fh):
            shop.add(row["name"])
    return shop


SHOP = load_shop()


def classify(name, typ):
    base = re.sub(r"#\d+$", "", name)
    if SIGN.match(name):
        return "sign"
    if ARROW.match(name):
        return "arrow"
    if CARD.match(name):
        return "card"
    if GRID.match(name):
        return "grid"
    if name in SHOP or base in SHOP:
        return "workshop"
    if typ == "EMPTY":
        return "rig"
    if SYN.search(name):
        return "near-miss"
    return "other"


def _finite_mat(m):
    return (isinstance(m, (list, tuple)) and len(m) == 3
            and all(isinstance(r, (list, tuple)) and len(r) == 4
                    and all(isinstance(x, (int, float))
                            and not isinstance(x, bool)
                            and math.isfinite(x) for x in r)
                    for r in m))


def judge(rec):
    """rec: before/after 3x4 matrices or None. One verdict by name;
    NaN/wrong type refuse, never CONTINUOUS."""
    a, b = rec["before"], rec["after"]
    if a is not None and not _finite_mat(a):
        return "NONFINITE"
    if b is not None and not _finite_mat(b):
        return "NONFINITE"
    if a is None and b is None:
        return "NONFINITE"
    if b is None:
        return "VANISH"
    if a is None:
        return "APPEAR"
    pos = math.dist([r[3] for r in a], [r[3] for r in b])
    ba = [math.sqrt(sum(x * x for x in r[:3])) for r in a]
    bb = [math.sqrt(sum(x * x for x in r[:3])) for r in b]
    if any(x <= 1e-9 for x in ba):
        return "NONFINITE"
    ratio = [bb[i] / ba[i] for i in range(3)]
    jump_pos = pos > POS_TOL
    jump_scale = any(abs(r - 1.0) > SCALE_TOL for r in ratio)
    if jump_pos and jump_scale:
        return "JUMP-POSITION+SCALE"
    if jump_pos:
        return "JUMP-POSITION"
    if jump_scale:
        return "JUMP-SCALE"
    return "CONTINUOUS"


def load_dump(dumpdir, stem):
    meta = json.load(open(os.path.join(dumpdir, stem + ".json")))
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(dumpdir, stem + ".mw.f32"), dtype="<f4",
                   mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dumpdir, stem + ".pres.u8"),
                     dtype="u1", mode="r").reshape(nf, nk)
    col = np.memmap(os.path.join(dumpdir, stem + ".col.f32"),
                    dtype="<f4", mode="r").reshape(nf, nk, 4)
    return meta, mw, pres, col


def snapshot(dumpdir, stem, idx):
    """Drawn non-camera keys at one frame: name -> (matrix, colour,
    type). Also returns (meta, camera matrix, drawn count)."""
    meta, mw, pres, col = load_dump(dumpdir, stem)
    i = idx % mw.shape[0]
    out = {}
    for k, name in enumerate(meta["keys"]):
        if meta["types"][name] == "CAMERA":
            continue
        m = np.asarray(mw[i, k], dtype=np.float64)
        basis = np.linalg.norm(m[:, :3], axis=1)
        if pres[i, k] > 0 and basis.max() > 1e-3 \
                and np.isfinite(m).all():
            out[name] = (m, np.asarray(col[i, k], dtype=np.float64),
                         meta["types"][name])
    ci = meta["keys"].index(meta["camera_key_exact"])
    cam = np.asarray(mw[i, ci], dtype=np.float64)
    return out, meta, cam


def compare(before, after):
    rows = []
    for name in sorted(set(before) | set(after)):
        a, b = before.get(name), after.get(name)
        typ = (a or b)[2]
        fam = classify(name, typ)
        verdict = judge({"before": a[0].tolist() if a else None,
                         "after": b[0].tolist() if b else None})
        pos = ratio = col = None
        if a and b:
            pos = float(np.linalg.norm(b[0][:, 3] - a[0][:, 3]))
            ba = np.linalg.norm(a[0][:, :3], axis=1)
            bb = np.linalg.norm(b[0][:, :3], axis=1)
            ratio = bb / ba
            col = float(np.abs(b[1] - a[1]).max())
        rows.append({"name": name, "family": fam, "type": typ,
                     "side": "common" if a and b else
                     ("only-before" if a else "only-after"),
                     "verdict": verdict, "pos": pos, "ratio": ratio,
                     "col": col})
    return rows


def summarise(label, rows):
    common = [r for r in rows if r["side"] == "common"]
    only_b = [r for r in rows if r["side"] == "only-before"]
    only_a = [r for r in rows if r["side"] == "only-after"]
    print("%s census source %d judged %d named_unjudged %d sum %d "
          "difference %d" % (label, len(rows), len(common),
                             len(only_b) + len(only_a),
                             len(common) + len(only_b) + len(only_a),
                             len(rows) - len(common) - len(only_b)
                             - len(only_a)))
    print("%s drawn_before %d drawn_after %d common %d only_before %d "
          "only_after %d" % (label, len(common) + len(only_b),
                             len(common) + len(only_a), len(common),
                             len(only_b), len(only_a)))
    print("%s verdicts %s" % (label, " ".join(
        "%s %d" % kv for kv in sorted(
            Counter(r["verdict"] for r in rows).items()))))
    print("%s families %s" % (label, " ".join(
        "%s %d" % kv for kv in sorted(
            Counter(r["family"] for r in rows).items()))))
    for fam in ("sign", "arrow", "card", "grid", "workshop", "rig",
                "near-miss", "other"):
        fr = [r for r in rows if r["family"] == fam]
        if fr:
            print("%s family %-9s keys %d common %d continuous %d "
                  "jump %d vanish %d appear %d" % (
                      label, fam, len(fr),
                      sum(r["side"] == "common" for r in fr),
                      sum(r["verdict"] == "CONTINUOUS" for r in fr),
                      sum(r["verdict"].startswith("JUMP") for r in fr),
                      sum(r["verdict"] == "VANISH" for r in fr),
                      sum(r["verdict"] == "APPEAR" for r in fr)))
    jumps = [r for r in common if r["verdict"].startswith("JUMP")]
    print("%s jump_total %d pos_max %.4f col_max %.4f" % (
        label, len(jumps),
        max((r["pos"] for r in common), default=0),
        max((r["col"] for r in common), default=0)))
    for r in sorted(jumps, key=lambda r: -r["pos"]):
        print("%s JUMP %s family %s pos %.4f ratio %s" % (
            label, r["name"], r["family"], r["pos"],
            " ".join("%.4f" % x for x in r["ratio"])))
    print("%s only_before_named %s" % (
        label, "; ".join(r["name"] for r in only_b)))
    print("%s only_after_named %s" % (
        label, "; ".join(r["name"] for r in only_a)))
    return common, only_b, only_a


def known_bad():
    ident = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]
    moved = [[1, 0, 0, 0.5], [0, 1, 0, 0], [0, 0, 1, 0]]
    scaled = [[0.84, 0, 0, 0], [0, 0.84, 0, 0], [0, 0, 0.84, 0]]
    cases = []

    def plant(name, typ, before, after, want):
        fam = classify(name, typ)
        got = judge({"before": before, "after": after})
        cases.append((name, fam, got, want, got == want))

    plant("Fleet | Speedboat", "MESH", ident, moved,
          "JUMP-POSITION")       # planted boat jumping across join
    plant("Models | panel", "MESH", ident, None,
          "VANISH")              # planted sign vanishing
    plant("B007 | LANGUAGE MODELS", "FONT", ident, ident,
          "CONTINUOUS")
    plant("Rim | speedboat", "MESH", ident, scaled, "JUMP-SCALE")
    plant("Shaft | speedboat", "MESH", ident,
          [[1.1, 0, 0, 0.4], [0, 1, 0, 0], [0, 0, 1, 0]],
          "JUMP-POSITION+SCALE")
    plant("Grid • divisions", "EMPTY", None, ident, "APPEAR")
    plant("Head | canoe", "EMPTY", ident,
          [[float("nan"), 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]],
          "NONFINITE")
    plant("Head | canoe", "EMPTY", ident, "moved", "NONFINITE")
    plant("models | panel", "MESH", ident, None, "VANISH")
    plant("Arrowhead.099", "MESH", ident, moved, "JUMP-POSITION")
    plant("Window apron", "MESH", ident, ident, "CONTINUOUS")
    for name, fam, got, want, ok in cases:
        print("plant %-24s family %-9s verdict %-20s want %-20s %s"
              % (name, fam, got, want, "ok" if ok else "MISMATCH"))
    assert classify("models | panel", "MESH") == "near-miss"
    assert classify("Models | panel", "MESH") == "sign"
    assert classify("Arrowhead.099", "MESH") == "arrow"
    assert all(c[4] for c in cases)
    # locked reference join through the same live path
    before, bmeta, bcam = snapshot(
        os.path.join(PROJ, "unit2-build/dump"), "gen", -1)
    after, ameta, acam = snapshot(
        os.path.join(PROJ, "unit3-build/dump-gen"), "gen", 0)
    rows = compare(before, after)
    common, only_b, only_a = summarise("reference", rows)
    print("reference camera_before %s camera_after %s "
          "camera_pos_delta %.4f camera_mat_delta %.4f" % (
              bmeta["camera_key_exact"], ameta["camera_key_exact"],
              float(np.linalg.norm(acam[:, 3] - bcam[:, 3])),
              float(np.abs(acam - bcam).max())))
    assert all(r["verdict"] == "CONTINUOUS" for r in common)
    print("KNOWN-BAD PASS")


def run():
    before, bmeta, bcam = snapshot(
        os.path.join(PROJ, "unit3-build/dump-gen-c06"), "gen", -1)
    after, ameta, acam = snapshot(
        os.path.join(PROJ, "unit4-build/dump"), "v3", 0)
    print("before_frame %d after_frame %d" % (bmeta["frames"][1],
                                              ameta["frames"][0]))
    print("pos_tol %.4f scale_tol %.4f" % (POS_TOL, SCALE_TOL))
    rows = compare(before, after)
    common, only_b, only_a = summarise("join", rows)
    print("camera_before %s camera_after %s camera_pos_delta %.4f "
          "camera_mat_delta %.4f" % (
              bmeta["camera_key_exact"], ameta["camera_key_exact"],
              float(np.linalg.norm(acam[:, 3] - bcam[:, 3])),
              float(np.abs(acam - bcam).max())))
    # camera steps either side of the join (still -> first move)
    _, _, bcam_prev = snapshot(
        os.path.join(PROJ, "unit3-build/dump-gen-c06"), "gen", -2)
    _, _, acam_next = snapshot(
        os.path.join(PROJ, "unit4-build/dump"), "v3", 1)
    print("camera_step_before %.4f camera_step_after %.4f" % (
        float(np.linalg.norm(bcam[:, 3] - bcam_prev[:, 3])),
        float(np.linalg.norm(acam_next[:, 3] - acam[:, 3]))))
    # light continuity (common LIGHT rows)
    lights = [r for r in common if r["type"] == "LIGHT"]
    print("light_common %d light_continuous %d %s" % (
        len(lights),
        sum(r["verdict"] == "CONTINUOUS" for r in lights),
        "; ".join(r["name"] for r in lights)))
    with open(os.path.join(OUT, "join.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["name", "family", "type", "side", "verdict",
                    "pos_delta", "ratio_min", "ratio_max",
                    "col_delta"])
        for r in rows:
            w.writerow([r["name"], r["family"], r["type"], r["side"],
                        r["verdict"],
                        "%.6f" % r["pos"] if r["pos"] is not None
                        else "",
                        "%.6f" % r["ratio"].min()
                        if r["ratio"] is not None else "",
                        "%.6f" % r["ratio"].max()
                        if r["ratio"] is not None else "",
                        "%.6f" % r["col"] if r["col"] is not None
                        else ""])
    print("csv_rows %d" % len(rows))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    if a.known_bad:
        known_bad()
    if a.u4:
        run()
