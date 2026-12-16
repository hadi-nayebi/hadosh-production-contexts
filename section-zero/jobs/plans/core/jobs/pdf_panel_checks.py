#!/usr/bin/env python3
"""DRAFT checks for PDF-PANEL-IMAGE v9 (D40/D41/D42 method). Not landed; proposed for
plans/core/jobs/pdf_panel_checks.py after Noema's view. Video-agnostic: every threshold is
a CLI argument filled at mint from injected standards (no constant baked here).

Modes
  comp  <plate> <ref> --min M          composition kept: SSIM of Sobel edge maps at 320x180
  zones <plate> --zones Z.json --max-std S   text zones calm (plate std inside each zone <= S)
  halo  <final> <plate> <ref> --masks M.png --max F  no carried-over background around overlays
  single <plate> --max-seam G --max-inset C  one image, not a collage: no full-height/width
                                        hard seam and no inset-collage corner (below)
  inset  <plate> --max C                inset-collage corner score alone (plant tests)
Exit 0 pass, 1 fail (one line reason). `--selftest` runs planted synthetic cases.
"""
import sys, json, argparse
import numpy as np
from PIL import Image, ImageFilter

W, H = 320, 180

def load(p, size=None, mode="RGB"):
    im = Image.open(p).convert(mode)
    if size: im = im.resize(size, Image.LANCZOS)
    return np.asarray(im).astype(float)

def edges(g):
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]; gy[1:-1, :] = g[2:, :] - g[:-2, :]
    e = np.hypot(gx, gy)
    return e / (e.max() or 1)

def ssim(a, b):
    # global-window SSIM on 8x8 blocks, averaged (no skimage dependency)
    c1, c2 = 0.01 ** 2, 0.03 ** 2; v = []
    for y in range(0, a.shape[0] - 8, 4):
        for x in range(0, a.shape[1] - 8, 4):
            p = a[y:y+8, x:x+8]; q = b[y:y+8, x:x+8]
            mp, mq = p.mean(), q.mean(); vp, vq = p.var(), q.var(); cv = ((p-mp)*(q-mq)).mean()
            v.append(((2*mp*mq+c1)*(2*cv+c2))/((mp*mp+mq*mq+c1)*(vp+vq+c2)))
    return float(np.mean(v))

def comp_score(plate, ref):
    a = Image.open(plate).convert("L").resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5))
    b = Image.open(ref).convert("L").resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5))
    return ssim(edges(np.asarray(a, float)), edges(np.asarray(b, float)))

def zones_std(plate, zones):
    im = Image.open(plate).convert("L"); w, h = im.size; g = np.asarray(im, float); out = []
    for z in zones:  # z = [x0,y0,x1,y1] normalised 0..1 of the panel
        x0, y0, x1, y1 = [int(round(v)) for v in (z[0]*w, z[1]*h, z[2]*w, z[3]*h)]
        if x1 - x0 < 4 or y1 - y0 < 4: raise SystemExit(f"FAIL zones: zone {z} degenerate")
        out.append(float(g[y0:y1, x0:x1].std()))
    return out

def halo_frac(final, plate, ref, masks):
    f = load(final); size = (f.shape[1], f.shape[0])
    p = load(plate, size); r = load(ref, size)
    m = load(masks, size, "L") > 127
    if m.sum() == 0: raise SystemExit("FAIL halo: empty overlay mask (overlay not recorded)")
    lum = f.mean(-1); sat = f.max(-1) - f.min(-1)
    ink = (lum < 125) & (sat < 45)
    cream = (f[..., 0] > 215) & (f[..., 1] > 205) & (f[..., 2] > 120)
    # carried background: equals the old reference, differs from the new plate, and is neither ink nor balloon/card paper
    carried = (np.abs(f - r).max(-1) < 10) & (np.abs(p - r).max(-1) > 30) & ~ink & ~cream & m
    return float(carried.sum() / m.sum())

def seam(plate):
    g = Image.open(plate).convert("L").resize((W, H), Image.LANCZOS); a = np.asarray(g, float)
    col = np.abs(np.diff(a, axis=1)); row = np.abs(np.diff(a, axis=0))
    # a collage split = a column/row whose step is strong along >=90% of its length
    cs = ((col > 40).mean(0)); rs = ((row > 40).mean(1))
    cs[:8] = cs[-8:] = 0; rs[:8] = rs[-8:] = 0
    return float(max(cs.max(), rs.max()))

def _seg_end_start(binary, minlen):
    # binary lines x positions; end[line,pos] = best strong-step density of a segment
    # ending at pos, start[line,pos] = best starting at pos; segment length >= minlen
    nlines, n = binary.shape
    c = np.concatenate([np.zeros((nlines, 1)), np.cumsum(binary, axis=1)], axis=1)
    end = np.zeros((nlines, n)); start = np.zeros((nlines, n))
    for L in range(minlen, n + 1):
        dens = (c[:, L:] - c[:, :-L]) / L
        end[:, L-1:] = np.maximum(end[:, L-1:], dens)
        start[:, :n-L+1] = np.maximum(start[:, :n-L+1], dens)
    return end, start

def inset_corner(plate):
    # An inset/quadrant collage leaves an interior corner: a vertical straight
    # strong-step segment (>=30% of panel height) meeting a horizontal one
    # (>=30% of width) at a shared endpoint. Score = min of the two segment
    # densities at the best interior corner. Measured 2026-12-16: inset plant
    # 0.926, synthetic centre inset 0.958, stamped D40 pilot P1-P4 0.465-0.625,
    # half-and-half collage 0.586 (the seam check catches that one). A small or
    # low-contrast inset can score below the bar; reviewer still judges.
    g = Image.open(plate).convert("L").resize((W, H), Image.LANCZOS); a = np.asarray(g, float)
    col = (np.abs(np.diff(a, axis=1)) > 40).astype(float).T   # x lines, y positions
    row = (np.abs(np.diff(a, axis=0)) > 40).astype(float)     # y lines, x positions
    ve, vs = _seg_end_start(col, int(0.3 * H)); he, hs = _seg_end_start(row, int(0.3 * W))
    score = np.minimum(np.maximum(ve, vs).T[:H-1, :W-1], np.maximum(he, hs)[:, :W-1])
    score[:10, :] = score[-10:, :] = 0; score[:, :10] = score[:, -10:] = 0
    return float(score.max())

def selftest():
    # Planted cases (n-2268: every trusted checker carries in-code plants).
    # Thresholds here are plant bars only; production bars come from standards.
    import tempfile, os
    rng = np.random.default_rng(7); cases = []
    def img(a):
        fd, path = tempfile.mkstemp(suffix=".png"); os.close(fd)
        Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(path); return path
    base = np.tile(np.linspace(90, 170, W), (H, 1)) + rng.normal(0, 3, (H, W))
    clean = img(base)
    inset = base.copy(); inset[50:130, 110:230] = 30  # interior rectangle = inset collage
    half = base.copy(); half[:, W//2:] += 90          # half-and-half split
    busy = img(rng.integers(0, 255, (H, W)).astype(float))
    cases.append(("inset plant FAILs inset bar", inset_corner(img(inset)) > 0.75))
    cases.append(("clean gradient PASSes inset bar", inset_corner(clean) <= 0.75))
    cases.append(("clean gradient PASSes seam bar", seam(clean) <= 0.45))
    cases.append(("half-and-half FAILs seam bar", seam(img(half)) > 0.45))
    cases.append(("comp identical PASSes", comp_score(clean, clean) >= 0.99))
    cases.append(("zones calm PASSes", zones_std(clean, [[0.1, 0.1, 0.4, 0.4]])[0] <= 40))
    cases.append(("zones busy FAILs", zones_std(busy, [[0.1, 0.1, 0.4, 0.4]])[0] > 40))
    bad = [n for n, ok in cases if not ok]
    for n, ok in cases: print(("ok  " if ok else "BAD ") + n)
    print(f"selftest {len(cases)-len(bad)}/{len(cases)}")
    sys.exit(1 if bad else 0)

def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest": selftest()
    ap = argparse.ArgumentParser(); ap.add_argument("mode"); ap.add_argument("paths", nargs="+")
    ap.add_argument("--min", type=float); ap.add_argument("--max", type=float)
    ap.add_argument("--max-std", type=float); ap.add_argument("--zones"); ap.add_argument("--masks")
    ap.add_argument("--max-seam", type=float); ap.add_argument("--max-inset", type=float)
    ap.add_argument("--measure", action="store_true")
    a = ap.parse_args()
    def need(v, n):
        if v is None or not np.isfinite(v): raise SystemExit(f"FAIL {a.mode}: {n} not filled (mint from injected standard)")
        return v
    if a.mode == "comp":
        s = comp_score(*a.paths[:2])
        if a.measure: print(f"{s:.3f}"); return
        mn = need(a.min, "--min");  ok = s >= mn
        print(("PASS" if ok else "FAIL") + f" comp edge-ssim {s:.3f} {'>=' if ok else '<'} {mn}"); sys.exit(0 if ok else 1)
    if a.mode == "zones":
        zs = json.load(open(a.zones)); stds = zones_std(a.paths[0], zs)
        if a.measure: print(" ".join(f"{s:.1f}" for s in stds)); return
        mx = need(a.max_std, "--max-std"); bad = [i for i, s in enumerate(stds) if s > mx]
        print(("FAIL" if bad else "PASS") + f" zones std {[round(s,1) for s in stds]} max {mx}" + (f" busy zones {bad}" if bad else "")); sys.exit(1 if bad else 0)
    if a.mode == "halo":
        fr = halo_frac(a.paths[0], a.paths[1], a.paths[2], a.masks)
        if a.measure: print(f"{fr:.4f}"); return
        mx = need(a.max, "--max"); ok = fr <= mx
        print(("PASS" if ok else "FAIL") + f" halo carried-background {fr:.4f} {'<=' if ok else '>'} {mx}"); sys.exit(0 if ok else 1)
    if a.mode == "inset":
        s = inset_corner(a.paths[0])
        if a.measure: print(f"{s:.3f}"); return
        mx = need(a.max, "--max"); ok = s <= mx
        print(("PASS" if ok else "FAIL") + f" inset-collage corner {s:.3f} {'<=' if ok else '>'} {mx}"); sys.exit(0 if ok else 1)
    if a.mode == "single":
        s = seam(a.paths[0]); c = inset_corner(a.paths[0])
        if a.measure: print(f"{s:.3f} {c:.3f}"); return
        mx = need(a.max_seam, "--max-seam"); mc = need(a.max_inset, "--max-inset")
        ok = s <= mx and c <= mc
        print(("PASS" if ok else "FAIL") + f" single-image seam {s:.3f} {'<=' if s <= mx else '>'} {mx}, inset corner {c:.3f} {'<=' if c <= mc else '>'} {mc}"); sys.exit(0 if ok else 1)
    raise SystemExit(f"FAIL unknown mode {a.mode}")

if __name__ == "__main__":
    main()
