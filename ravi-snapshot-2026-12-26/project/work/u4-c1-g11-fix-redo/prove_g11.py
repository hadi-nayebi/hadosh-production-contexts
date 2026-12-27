#!/usr/bin/env python3
"""U4-C1-G11-FIX-REDO2 proof (re-runnable after make_fill: plan/load from spec-basis): ONE geometry (geometry.py head-origin datum),
judged by gate_u4_gen.check itself on translated dump matrices f1-680.
Baseline FAIL 12 -> design PASS all pairs settled+moving >=8 px (no failing,
no moving flags); offset search on this geometry; known-bads FAIL by name
(rise-only, offset-only tray, half offset, old declared tilt geometry)."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geometry as GEO
import gate_u4_gen as G
import prove_g11 as P

NF = GEO.NF
cfg, meta, mw, pres, col, ch, d, vmeta, vmw, vd, bboxes = GEO.load()
_, arrows, items, bmap, plans = GEO.plan()
print("hub", cfg["hub"], "boats", len(cfg["boats"]))
for b in cfg["boats"]:
    print("plan", b, "length %.4f head_len %.4f overlap %s" %
          (items[b]["length"], plans[b]["head_len"], items[b]["overlap"]))

# head_z keys (linear interp) fitted to v3 evaluated Head z
keys, head_z, fit_err = {}, {}, {}
for b in cfg["boats"]:
    k, err, z = GEO.head_z_keys(vmw, vd, b)
    keys[b], fit_err[b] = k, err
    head_z[b] = GEO.interp_keys(k, np.arange(1, NF + 1, dtype=np.float64))
    print("head_z", b, "keys", len(k), "fit_max_err %.6f" % err,
          "z_f613 %.3f" % head_z[b][612])
assert max(fit_err.values()) <= 0.01, fit_err
print("head_z fit max err overall %.6f" % max(fit_err.values()))

# q(t) and XY formula identity vs GEN dump
qinfo = GEO.q_of(mw, d, cfg, items, bmap, plans)
qs = {b: qinfo[b][0] for b in cfg["boats"]}
max_perp = max(float(np.abs(qinfo[b][2]).max()) for b in cfg["boats"])
print("q ranges", {b: (round(float(qs[b].min()), 4), round(float(qs[b].max()), 4)) for b in cfg["boats"]})
print("GEN head XY perp max %.6f u (formula XY == GEN XY)" % max_perp)
assert max_perp < 1e-3
pos = GEO.head_pos(cfg, items, bmap, plans, qs, head_z)
max_xy = max(float(np.abs(pos[b][:, :2] - np.asarray(mw[:NF, d.idx[f"Head | {b}"], :2, 3])).max())
             for b in cfg["boats"])
print("design H XY vs GEN head XY max diff %.6f u" % max_xy)
assert max_xy < 1e-3
# settled tip relation example
for b in ("houseboat", "speedboat", "longship"):
    hub = np.array(cfg["hub"]); H = pos[b][612]; u = (H - hub) / np.linalg.norm(H - hub)
    print("settled f613", b, "H", np.round(H, 3), "head_len %.4f" % plans[b]["head_len"],
          "tip_z %.3f = head_z %.3f + head_len*u_z %.3f" %
          (H[2] + plans[b]["head_len"] * u[2], H[2], plans[b]["head_len"] * u[2]))

# replica judge on design geometry, all cards (for worst-pair numbers + search)
P.CARDS = list(cfg["boats"])
judge = P.Judge(cfg, meta, mw, ch, d, bboxes)
chans = list(meta["channels"])
lens = np.asarray(ch[:NF, chans.index("camera|lens")], dtype=np.float64)
sensor = np.asarray(ch[:NF, chans.index("camera|sensor_width")], dtype=np.float64)
pts = []
for pk, kind, pn, px, valid in judge.points:
    if kind == "Head":
        px, v2 = P.project(judge.cam, lens, sensor, pos[pk])
        valid = valid & v2
    pts.append((pk, kind, pn, px, valid))
judge.points = pts


def search(boat):
    best = None
    for step, span, cx, cy in ((0.02, 0.40, 0.0, 0.0), (0.005, 0.03, None, None),
                               (0.001, 0.008, None, None)):
        if cx is None:
            cx, cy = best[1], best[2]
        n = int(span / step)
        for ix in range(-n, n + 1):
            for iy in range(-n, n + 1):
                off = (cx + ix * step, cy + iy * step)
                s, mv, margin, _ = judge.score(boat, off)
                if s >= 10.0 and mv >= 8.0 and margin >= 4.0:
                    cand = (math.hypot(*off), off[0], off[1], s, mv, margin)
                    if best is None or cand[0] < best[0] - 1e-12:
                        best = cand
        print("search", boat, "step", step, "best |off| %.3f off (%.3f,%.3f) settled %.1f moving %.1f margin %.1f"
              % (best[0], best[1], best[2], best[3], best[4], best[5]))
    return (round(best[1], 3), round(best[2], 3))


offsets = {boat: search(boat) for boat in GEO.CARDS}
print("offsets", offsets)
stored = {k: tuple(v) for k, v in json.load(open(os.path.join(GEO.HERE, "offsets.json"))).items()}
assert offsets == stored, ("searched offsets %r != stored offsets.json %r the fill was built "
                           "from; rerun make_fill" % (offsets, stored))
print("offsets == stored offsets.json (fill basis unchanged)")
json.dump(offsets, open(os.path.join(GEO.HERE, "offsets.json"), "w"), indent=1)

# worst over ALL cards on design geometry (replica)
worst = []
for boat in cfg["boats"]:
    off = offsets.get(boat, (0.0, 0.0))
    s, mv, margin, pairs = judge.score(boat, off)
    print("DESIGN replica", boat, "worst settled %.1f moving %.1f margin %.1f" % (s, mv, margin))
    for pn, row in pairs.items():
        for cls, (gap, fr) in row.items():
            worst.append((gap, boat, pn, cls, fr))
worst.sort()
print("DESIGN worst pairs all cards", [(round(w[0], 1), w[1], w[2], w[3], w[4]) for w in worst[:6]])
ws = min(w[0] for w in worst if w[3] == "settled")
wm = min(w[0] for w in worst if w[3] == "moving")
print("DESIGN worst settled %.1f worst moving %.1f" % (ws, wm))
assert ws >= 8.0 and wm >= 8.0


def gate(label, head_positions, offs):
    mw2 = np.array(mw[:NF], dtype=np.float64)
    moved = []
    if head_positions is not None:
        for b, p in head_positions.items():
            mw2[:, d.idx[f"Head | {b}"], :3, 3] = p
            moved.append(f"Head | {b}")
    for boat, off in offs.items():
        for name in (f"Word | {boat}", f"Rim | {boat}", f"Glaze | {boat}"):
            if name in d.idx:
                mw2[:, d.idx[name], 0, 3] += off[0]
                mw2[:, d.idx[name], 1, 3] += off[1]
                moved.append(name)
    meta2 = dict(meta, frames=[1, NF],
                 shapes=dict(meta["shapes"], **{"pres.u8": [NF, len(meta["keys"])]}))
    rows, flags, g11 = G.check(meta2, mw2, pres[:NF], col[:NF], ch[:NF], cfg,
                               rng=(1, NF), bboxes=bboxes)
    row = [r for r in rows if r[0] == "G11"][0]
    print(label, "G11", "PASS" if row[1] else "FAIL", row[2])
    print(label, "failing", len(g11["failing"]), "flagged", len(g11["flagged"]))
    for f in g11["failing"]:
        print("   ", f["card"], "vs", f["point"], f.get("settled"), f.get("moving"))
    return row[1], g11, moved, mw2


zero = {b: (0.0, 0.0) for b in GEO.CARDS}
half = {b: (o[0] / 2, o[1] / 2) for b, o in offsets.items()}
ok, g11, _, _ = gate("BASELINE", None, zero)
assert not ok and len(g11["failing"]) == 12
ok, g11, moved, mw2 = gate("DESIGN", pos, offsets)
assert ok and not g11["failing"] and not g11["flagged"], g11
diff = np.abs(mw2 - np.asarray(mw[:NF], dtype=np.float64)).max(axis=(0, 2, 3))
changed = sorted(meta["keys"][i] for i in np.nonzero(diff > 0)[0])
print("census changed objects", changed)
print("census changed count", len(changed))
assert set(changed) == set(moved)

tilt = GEO.tilt_pos(cfg, items, bmap, plans, qs, head_z)
for label, hp, offs in (
        ("KNOWN-BAD rise-only", pos, zero),
        ("KNOWN-BAD offset-only-tray", None, offsets),
        ("KNOWN-BAD half-offset", pos, half),
        ("KNOWN-BAD old-declared-tilt", tilt, offsets)):
    ok, g11, _, _ = gate(label, hp, offs)
    assert not ok and g11["failing"], label
print("PROVE OK offsets", offsets, "worst settled %.1f worst moving %.1f" % (ws, wm))
