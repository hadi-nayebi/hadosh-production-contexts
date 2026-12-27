#!/usr/bin/env python3
"""U4-C1-G11-FIX proof.

Design (README.md): restore the head rise. Unit 4's third number lifts each
arrow tip to its speed height (v3: Head z 0.12 -> per-boat 0.82..2.38;
narration 'speedboat points above it / houseboat points below', NE-2 'arrow
tip/card rises'). GEN kept the Unit 3 tray arrows (Head/Shaft z0.144 all C1),
so the houseboat card, crossing the tray head row in projection, covers
8 heads settled+moving; no XY card route clears it (card 189px wide, head
row spans x452-865 at f613, crossing unavoidable -- search log in README).
With heads risen (GEN head XY + v3 evaluated head Z, spec math on dump
positions; no Blender, slot busy) houseboat clears and only the CC-1/CC-2
card nudges remain: houseboat (0,-0.02), speedboat clearance-searched.

Proof: baseline gate G11 FAIL 12 pairs -> design gate G11 PASS via
gate_u4_gen.check itself on translated dump matrices; 12-pair table
before/after; census diff only declared objects; known-bads (no rise /
no card offset / half offset) FAIL by name; C2/C3 settled extrapolation
(static spec positions after f633 + v3 camera f681-1962)."""
import json, math, os, re, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in ("unit4-build", "kit", "unit3-build"):
    sys.path.insert(0, os.path.join(ROOT, p))
import gate_u4_gen as G

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC_COPY = os.path.join(HERE, "spec-copy")
BLENDS = [os.path.join(ROOT, "unit4-build/Picture-04-GEN-c01.blend"),
          os.path.join(ROOT, "unit4-build/assets/u4_props.blend")]
CARDS = ["houseboat", "speedboat"]
NF = 680

def load():
    cfg = G.config(SPEC_COPY)
    meta, mw, pres, col, ch = G.load_dump(os.path.join(ROOT, "unit4-build/dump-gen-c01"), "gen")
    vmeta, vmw, vpres, vcol, vch = G.load_dump(os.path.join(ROOT, "unit4-build/dump-gen-c01"), "v3")
    d, vd = G.Dump(meta, mw, pres, col, ch), G.Dump(vmeta, vmw, vpres, vcol, vch)
    names = [n for n in meta["keys"] if n.startswith("Rim | ")
             and n.split(" | ", 1)[1] in cfg["boats"] and d.drawn(n)[:NF].any()]
    return cfg, meta, mw, pres, col, ch, d, vmeta, vmw, vd, G.bboxes_from_blends(BLENDS, names)

def project(cam, lens, sensor, pts):
    nf = pts.shape[0]
    cm = np.zeros((nf, 4, 4)); cm[:, :3, :] = cam; cm[:, 3, 3] = 1.0
    inv = np.linalg.inv(cm)
    rel = np.einsum("fij,fj->fi", inv[:, :3, :3], pts) + inv[:, :3, 3]
    depth = -rel[:, 2]
    fpx = lens / sensor * 1280.0
    return (np.stack([640.0 + fpx * rel[:, 0] / depth,
                      360.0 - fpx * rel[:, 1] / depth], axis=1), depth > 0.1)

class Judge:
    """Gate G11 replica (Rim bbox rect vs Head/Map pin origins)."""
    def __init__(self, cfg, meta, mw, ch, d, bboxes, head_z=None):
        self.cfg, self.d, self.nf = cfg, d, NF
        chans = list(meta["channels"])
        self.cam = np.asarray(mw[:NF, d.idx[meta["camera_key_exact"]]], dtype=np.float64)
        self.lens = np.asarray(ch[:NF, chans.index("camera|lens")], dtype=np.float64)
        self.sensor = np.asarray(ch[:NF, chans.index("camera|sensor_width")], dtype=np.float64)
        cm = np.zeros((NF, 4, 4)); cm[:, :3, :] = self.cam; cm[:, 3, 3] = 1.0
        self.inv = np.linalg.inv(cm)
        self.fpx = (self.lens / self.sensor * 1280.0)[:, None]
        self.mw = np.asarray(mw[:NF], dtype=np.float64)
        self.points = []
        for n in d.keys:
            m = re.match(r"^(Map pin|Head) \| (?P<k>[^|]+)$", n)
            if m and m.group("k") in cfg["boats"]:
                pts = np.array(self.mw[:, d.idx[n], :, 3])
                if head_z is not None and m.group(1) == "Head":
                    pts[:, 2] = head_z[n]
                px, valid = project(self.cam, self.lens, self.sensor, pts)
                self.points.append((m.group("k"), m.group(1), n, px,
                                    valid & d.drawn(n)[:NF]))
        self.corners_world, self.drawn = {}, {}
        for boat in CARDS:
            cn = "Rim | " + boat
            lo3, hi3 = [np.array(v) for v in bboxes[cn]]
            corners = np.array([[x, y, z] for x in (lo3[0], hi3[0])
                                for y in (lo3[1], hi3[1]) for z in (lo3[2], hi3[2])])
            cmw = self.mw[:, d.idx[cn]]
            self.corners_world[boat] = (np.einsum("cj,fij->fci", corners, cmw[:, :, :3])
                                        + cmw[:, None, :, 3])
            self.drawn[boat] = d.drawn(cn)[:NF]

    def rects(self, boat, off):
        world = self.corners_world[boat] + np.array([off[0], off[1], 0.0])
        rel = np.einsum("fij,fcj->fci", self.inv[:, :3, :3], world) + self.inv[:, None, :3, 3]
        depth = -rel[:, :, 2]
        px = np.stack([640.0 + self.fpx * rel[:, :, 0] / depth,
                       360.0 - self.fpx * rel[:, :, 1] / depth], axis=2)
        valid = (depth > 0.1).all(axis=1) & self.drawn[boat]
        rect = np.stack([px[:, :, 0].min(1), px[:, :, 1].min(1),
                         px[:, :, 0].max(1), px[:, :, 1].max(1)], axis=1)
        centre = px.mean(axis=1)
        speed = np.zeros(self.nf)
        speed[1:] = np.linalg.norm(centre[1:] - centre[:-1], axis=1)
        speed[1:][~valid[:-1]] = 0.0
        return rect, valid, speed

    def pairs(self, boat, off):
        rect, valid, speed = self.rects(boat, off)
        moving = speed > G.limits()["moving_px"]
        out = {}
        for pk, kind, pn, px, pvalid in self.points:
            if kind == "Map pin" and pk == boat:
                continue
            m = valid & pvalid
            if not m.any():
                continue
            dx = np.maximum(np.maximum(rect[:, 0] - px[:, 0], px[:, 0] - rect[:, 2]), 0.0)
            dy = np.maximum(np.maximum(rect[:, 1] - px[:, 1], px[:, 1] - rect[:, 3]), 0.0)
            gap = np.hypot(dx, dy)
            inside = (dx == 0.0) & (dy == 0.0)
            gap[inside] = -np.minimum(np.minimum(px[inside, 0] - rect[inside, 0],
                                                 rect[inside, 2] - px[inside, 0]),
                                      np.minimum(px[inside, 1] - rect[inside, 1],
                                                 rect[inside, 3] - px[inside, 1]))
            row = {}
            for cls, cmask in (("settled", m & ~moving), ("moving", m & moving)):
                if cmask.any():
                    i = int(np.argmin(np.where(cmask, gap, np.inf)))
                    row[cls] = (float(gap[i]), i + 1)
            out[pn] = row
        return out, rect, valid

    def score(self, boat, off):
        pairs, rect, valid = self.pairs(boat, off)
        s = min((v["settled"][0] for v in pairs.values() if "settled" in v), default=999)
        mv = min((v["moving"][0] for v in pairs.values() if "moving" in v), default=999)
        r = rect[valid]
        margin = min(r[:, 0].min(), r[:, 1].min(), 1280 - r[:, 2].max(), 720 - r[:, 3].max())
        return s, mv, float(margin), pairs

def search(judge, boat):
    best = None
    for step, span, cx, cy in ((0.02, 0.40, 0.0, 0.0),
                               (0.005, 0.03, None, None),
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
        print(f"search {boat} step {step}: |off| {best[0]:.3f} off "
              f"({best[1]:.3f},{best[2]:.3f}) settled {best[3]:.1f} "
              f"moving {best[4]:.1f} margin {best[5]:.1f}")
    return (round(best[1], 3), round(best[2], 3))

def gate_g11(cfg, meta, mw, pres, col, ch, d, bboxes, offsets, head_z):
    mw2 = np.array(mw[:NF], dtype=np.float64)
    moved = []
    if head_z is not None:
        for n, z in head_z.items():
            mw2[:, d.idx[n], 2, 3] = z
            moved.append(n)
    for boat, off in offsets.items():
        for name in ("Word | " + boat, "Rim | " + boat, "Glaze | " + boat):
            if name in d.idx:
                mw2[:, d.idx[name], 0, 3] += off[0]
                mw2[:, d.idx[name], 1, 3] += off[1]
                moved.append(name)
    meta2 = dict(meta, frames=[1, NF],
                 shapes=dict(meta["shapes"], **{"pres.u8": [NF, len(meta["keys"])]}))
    rows, flags, g11 = G.check(meta2, mw2, pres[:NF], col[:NF], ch[:NF], cfg,
                               rng=(1, NF), bboxes=bboxes)
    return [r for r in rows if r[0] == "G11"][0], flags, g11, moved, mw2

def main():
    cfg, meta, mw, pres, col, ch, d, vmeta, vmw, vd, bboxes = load()
    head_z = {f"Head | {b}": np.asarray(vmw[:NF, vd.idx[f"Head | {b}"], 2, 3],
                                        dtype=np.float64) for b in cfg["boats"]}
    print("settled tip z per boat (v3 f613):",
          {b: round(float(head_z[f'Head | {b}'][612]), 3) for b in cfg["boats"]})
    base_j = Judge(cfg, meta, mw, ch, d, bboxes)
    design_j = Judge(cfg, meta, mw, ch, d, bboxes, head_z=head_z)
    base_pairs = {}
    for boat in CARDS:
        s, mv, margin, pairs = base_j.score(boat, (0.0, 0.0))
        base_pairs[boat] = pairs
        print(f"BASE {boat}: worst settled {s:.1f} moving {mv:.1f} margin {margin:.1f}")
    row, flags, g11, _, _ = gate_g11(cfg, meta, mw, pres, col, ch, d, bboxes,
                                     {b: (0.0, 0.0) for b in CARDS}, None)
    print("BASE gate G11", "PASS" if row[1] else "FAIL", row[2])
    assert not row[1] and len(g11["failing"]) == 12

    offsets = {boat: search(design_j, boat) for boat in CARDS}
    print("offsets", offsets)
    json.dump(offsets, open(os.path.join(HERE, "offsets.json"), "w"), indent=1)

    print("card | point | settled before -> after | moving before -> after")
    nfail = 0
    for boat in CARDS:
        s, mv, margin, pairs = design_j.score(boat, offsets[boat])
        print(f"DESIGN {boat}: worst settled {s:.1f} moving {mv:.1f} margin {margin:.1f}")
        for pn in sorted(pairs):
            b, a = base_pairs[boat].get(pn, {}), pairs[pn]
            was = (("settled" in b and b["settled"][0] < 8.0) or
                   ("moving" in b and b["moving"][0] < 0.0))
            if not was:
                continue
            nfail += 1
            def fmt(r, cls):
                return f"{r[cls][0]:.1f}@f{r[cls][1]}" if cls in r else "-"
            print(f"{boat} | {pn} | {fmt(b,'settled')} -> {fmt(a,'settled')} | "
                  f"{fmt(b,'moving')} -> {fmt(a,'moving')}")
    print("failing pairs tabled", nfail)
    assert nfail == 12

    row, flags, g11, moved, mw2 = gate_g11(cfg, meta, mw, pres, col, ch, d,
                                           bboxes, offsets, head_z)
    print("DESIGN gate G11", "PASS" if row[1] else "FAIL", row[2])
    print("DESIGN flags", flags)
    assert row[1] and not g11["failing"]

    diff = np.abs(mw2 - np.asarray(mw[:NF], dtype=np.float64)).max(axis=(0, 2, 3))
    changed = [meta["keys"][i] for i in np.nonzero(diff > 0)[0]]
    print("census changed objects", sorted(changed))
    assert set(changed) == set(moved)
    print("census changed count", len(changed))

    for label, offs, hz in (
            ("rise-no-card-offset", {b: (0.0, 0.0) for b in CARDS}, head_z),
            ("card-offset-no-rise", offsets, None),
            ("half-card-offset", {b: (o[0] / 2, o[1] / 2) for b, o in offsets.items()}, head_z)):
        r2, f2, g2, _, _ = gate_g11(cfg, meta, mw, pres, col, ch, d, bboxes, offs, hz)
        print(f"KNOWN-BAD {label}: G11 {'PASS' if r2[1] else 'FAIL'} "
              f"failing {len(g2['failing'])}: "
              f"{[x['card'] + ' vs ' + str(x['point']) for x in g2['failing']]}")
        assert not r2[1] and g2["failing"], label
    print("PROVE OK offsets", offsets)

if __name__ == "__main__":
    main()
