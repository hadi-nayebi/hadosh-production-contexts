"""REV-U3-GATE-G9-NOARROW own plants through gate_u3_gen.check().
Distinct offsets/axes/frames from the builder selftest. Live dumps read-only,
mutations on in-memory copies only."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(PROJ, "unit3-build"))
import gate_u3_gen as G  # noqa: E402

cfg = G.config()
HUB = np.array(cfg["hub"], dtype=np.float64)
results = []


def record(name, rows, code, want):
    got = [r for r in rows if r[0] == code]
    ok = bool(got) and got[0][1] == want
    results.append(ok)
    print("%s %-42s %s want %s -- %s" % (
        "ok  " if ok else "BAD ", name, code,
        "PASS" if want else "FAIL", got[0][2] if got else "NO ROW"))


def synth(nf=12, grid_frames=None, shaft_frames=(), rod_frames=(),
          grid_off=(0, 0, 0), grid_off_frame=None, shaft_tail_off=(0, 0, 0),
          rod_z_off=0.0, grid_alpha=1.0, nan_grid=False):
    """grid/shaft/rod drawn on the given frame index sets (default grid all)."""
    if grid_frames is None:
        grid_frames = range(nf)
    keys = [G.GRID_GEN, "Camera", "Shaft | " + cfg["boats"][0],
            "Rod | B023 EARLIER"]
    mw = np.zeros((nf, len(keys), 3, 4))
    for j in range(len(keys)):
        mw[:, j, 0, 0] = mw[:, j, 1, 1] = mw[:, j, 2, 2] = 1.0
    mw[:, 0, :, :3] *= cfg["size"]
    mw[:, 0, :, 3] = HUB + np.array(grid_off, dtype=np.float64)
    if grid_off_frame is not None:
        i, off = grid_off_frame
        mw[i, 0, :, 3] = HUB + np.array(off, dtype=np.float64)
    if nan_grid:
        mw[3, 0, 0, 3] = np.nan
    # unit shaft, +Z to head, tail = origin - 0.5 Zcol; put tail at hub+off
    mw[:, 2, :, 3] = HUB + np.array(shaft_tail_off) + [0, 0, 0.5]
    mw[:, 3, :, 3] = HUB + [0.2, 0.0, rod_z_off]
    meta = dict(eval_mode="depsgraph", not_evaluated=[], late_keys=[],
                unreadable=[], keys=keys, frames=[1, nf],
                shapes={"pres.u8": [nf, len(keys)]},
                camera_key_exact="Camera",
                channels=["camera|lens", "camera|sensor_width"], libraries=[])
    ch = np.tile([35.0, 36.0], (nf, 1))
    pres = np.zeros((nf, len(keys)), dtype=np.uint8)
    pres[:, 1] = 1
    for i in grid_frames:
        pres[i, 0] = 1
    for i in shaft_frames:
        pres[i, 2] = 1
    for i in rod_frames:
        pres[i, 3] = 1
    col = np.ones((nf, len(keys), 4))
    col[:, 0, 3] = grid_alpha
    return G.check(meta, mw, pres, col, ch, cfg, rng=(1, nf))[0]


# --- task plants
record("arrowless grid on hub", synth(), "G9", True)
record("arrowless grid off hub +x0.01", synth(grid_off=(0.01, 0, 0)), "G9", False)
record("arrow without grid (shaft)", synth(grid_frames=(), shaft_frames=range(12)), "G9", False)
record("arrow without grid (rod)", synth(grid_frames=(), rod_frames=range(12)), "G9", False)

# --- boundary / every-frame / drawn definition
record("arrowless off hub_u*0.99", synth(grid_off=(0, 0.99e-4, 0)), "G9", True)
record("arrowless off hub_u*1.01", synth(grid_off=(0, 1.01e-4, 0)), "G9", False)
record("arrowless off one frame f8", synth(grid_off_frame=(7, (0, -0.002, 0))), "G9", False)
record("grid alpha 0 + shaft drawn", synth(grid_alpha=0.0, shaft_frames=range(12)), "G9", False)
rows = synth(nan_grid=True)
record("NaN grid origin arrowless (G0)", rows, "G0", False)
print("     NaN case rows:", [(c, o) for c, o, _ in rows])

# --- arrow ranges unchanged
record("shaft tail on hub", synth(shaft_frames=range(12)), "G9", True)
record("shaft tail off hub +x0.005", synth(shaft_frames=range(12), shaft_tail_off=(0.005, 0, 0)), "G9", False)
record("rod plane z = hub", synth(rod_frames=range(12)), "G9", True)
record("rod plane z hub+0.01", synth(rod_frames=range(12), rod_z_off=0.01), "G9", False)
record("no grid no arrow chunk", synth(grid_frames=()), "G9", True)
record("full-unit no subject", synth(nf=G.UNIT_FRAMES, grid_frames=()), "G9", False)

# --- disjoint probe: grid drawn first half, shaft second half only
record("DISJOINT shaft tail off hub 0.05",
       synth(grid_frames=range(6), shaft_frames=range(6, 12),
             shaft_tail_off=(0.05, 0, 0)), "G9", False)
record("DISJOINT rod z off 0.05",
       synth(grid_frames=range(6), rod_frames=range(6, 12), rod_z_off=0.05),
       "G9", False)

# --- live dumps (read-only; mutations on copies)
def live(dump_dir, label, rng=None):
    meta, mw, pres, col, ch = G.load_dump(os.path.join(PROJ, dump_dir), label)
    return meta, mw, pres, col, ch, G.check(meta, mw, pres, col, ch, cfg, rng=rng)[0]

_, _, _, _, _, rows = live("unit3-build/dump-gen-c02", "gen", (843, 1300))
for code in ("G0", "G8", "G9", "G10", "G11", "FONT"):
    record("live GEN c02 843-1300", rows, code, True)

meta, mw, pres, col, ch, _ = live("unit3-build/dump-gen-c02", "gen", (843, 1300))
gi = meta["keys"].index(G.GRID_GEN)
m2 = np.array(mw, dtype=np.float64)
m2[:, gi, 0, 3] += 0.01
record("live GEN c02 grid +x0.01",
       G.check(meta, m2, pres, col, ch, cfg, rng=(843, 1300))[0], "G9", False)

_, _, _, _, _, rows = live("unit3-build/dump-gen", "gen")
for code in ("G0", "G8", "G9", "G10", "G11", "FONT"):
    record("live GEN C1 reference", rows, code, True)

# v6: arrow ranges unchanged (G9 FAIL) + arrowless c02-range grid off hub FAIL
vmeta, vmw, vpres, vcol, vch, rows = live("unit3-build/dump-gen", "v6")
record("live v6 full unit", rows, "G9", False)
record("live v6 full unit G8", rows, "G8", True)
rows = G.check(vmeta, vmw, vpres, vcol, vch, cfg, rng=(843, 1300))[0]
record("live v6 arrowless 843-1300", rows, "G9", False)

# --- disjoint census on live data: drawn Shaft/Rod frames with grid not drawn
def census(dump_dir, label, rng=None):
    meta, mw, pres, col, ch = G.load_dump(os.path.join(PROJ, dump_dir), label)
    d = G.Dump(meta, mw, pres, col, ch)
    grid = next(n for n in (G.GRID_GEN,) + G.GRID_V6 if n in d.idx)
    lo = max(rng[0], d.f0) if rng else d.f0
    hi = min(rng[1], d.f0 + mw.shape[0] - 1) if rng else d.f0 + mw.shape[0] - 1
    sl = slice(lo - d.f0, hi - d.f0 + 1)
    g = d.drawn(grid)[sl]
    import re
    tot = {}
    for name in d.keys:
        if re.match(r"^(Shaft \| [^|]+|(Rod|Arrowhead) \| B023 .+)$", name):
            dr = d.drawn(name)[sl]
            if dr.any():
                tot[name] = (int(dr.sum()), int((dr & ~g).sum()))
    print("census %s/%s f%d-%d grid drawn %d f; arrows (drawn, drawn-without-grid): %s"
          % (dump_dir, label, lo, hi, int(g.sum()), tot))
    return tot

census("unit3-build/dump-gen", "v6")
census("unit3-build/dump-gen", "gen")
census("unit3-build/dump-gen-c02", "gen", (843, 1300))

print("PROBES %d/%d as expected" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
