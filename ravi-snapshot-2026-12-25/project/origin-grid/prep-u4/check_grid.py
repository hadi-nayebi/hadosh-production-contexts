"""Grid-only line-end check (fade review, Dec 23 20:10). The in-place check measured crossings, arrows and backdrop;
this one measures the grid alone:
  D = render with one line family  -  render with no grid lines        (luma, 0-255 units; background = 0)
  per line: walk the projected centre polyline 1 px at a time and INTEGRATE D across +-4 px of the line
            (mean over a fixed 9 px width, so the units stay 0-255), smooth the profile over 7 px,
            then the max step between successive px (limit 2/255) over the fade zone (the endpoint to 60 px past
            where the fade reaches 1; the outer-45% step is reported too, with its position, but that stretch
            also contains the ellipse ring and the axes crossing the line, which are mid-line features, not ends),
            excluding stretches hidden behind other objects (occlusion mask: grid-only render vs full-scene
            difference), and the level at the end, mean of the last 5 px (limit 3/255).
            Ends off frame are reported, not failed.
  boundary: sample the same D on the oval edge (rho = 1, the old hard boundary; the line-end polyline through every
            line end) and 12 px outside it, and along a line just inside (rho = 0.97): a visible contour would show
            as a level above 3/255 on the edge, or a step between neighbouring samples. Reported per family.
python3 check_grid.py proj.json iso_dir before|after OUT.json"""
import sys, json, math
import numpy as np
from PIL import Image
proj, idir, tag, out = sys.argv[1:5]
P = json.load(open(proj)); W, H = P["W"], P["H"]
def luma(path): a = np.asarray(Image.open(path).convert('RGB'), float); return .2126*a[..., 0] + .7152*a[..., 1] + .0722*a[..., 2]
fam = lambda n: 'prin' if n.startswith('Principal') else ('hist' if 'history' in n else 'size')
HALF, SM = 4, 7
def walk(D, pts):
    """[(x, y, integrated level)] at 1 px steps along the polyline; level None where the 9 px strip leaves frame."""
    res = []
    for a, b in zip(pts, pts[1:]):
        (x0, y0), (x1, y1) = a[:2], b[:2]
        seg = math.hypot(x1-x0, y1-y0); nst = max(1, int(round(seg)))
        f0, f1 = (a[3] if len(a) > 3 else 1.), (b[3] if len(b) > 3 else 1.)
        tx, ty = (x1-x0)/max(seg, 1e-9), (y1-y0)/max(seg, 1e-9); nx, ny = -ty, tx
        for s in range(nst):
            x, y = x0 + tx*s, y0 + ty*s; p_fade = f0 + (f1-f0)*s/max(nst,1); v = []
            for k in range(-HALF, HALF+1):
                xi, yi = int(round(x+nx*k)), int(round(y+ny*k))
                v.append(D[yi, xi] if 0 <= xi < W and 0 <= yi < H else None)
            res.append((x, y, None if None in v else float(np.mean(v)), p_fade))
    return res
def smooth(c, k=SM):
    c = np.asarray(c, float); pad = np.pad(c, k//2, mode='edge')
    return np.convolve(pad, np.ones(k)/k, mode='valid')
report = {}
for f, lines in P["frames"].items():
    f = int(f); base = luma(f"{idir}/nogrid/f{f:04d}.png")
    D = {g: luma(f"{idir}/{tag}-{g}/f{f:04d}.png") - base for g in ('hist', 'size', 'prin')}
    grid = luma(f"{idir}/{tag}-gridonly/f{f:04d}.png") - base          # grid alone, nothing in front
    full = luma(f"proof/{tag}/f{f:04d}.png") - base                    # what the grid adds in the real frame
    occl = (grid > 12) & (full < .5 * grid)                            # grid light that never reaches the frame
    fr = {}
    for n, d in lines.items():
        pts = [p for p in d["pts"] if p[2] > 0]
        w = walk(D[fam(n)], pts)
        vis = [i for i, p in enumerate(w) if p[2] is not None]
        if len(vis) < 20: fr[n] = {"status": "off frame"}; continue
        i0, i1 = vis[0], vis[-1]
        raw = np.array([w[i][2] if w[i][2] is not None else 0. for i in range(i0, i1+1)])
        hidden = np.array([occl[int(round(w[i][1])), int(round(w[i][0]))] if w[i][2] is not None else False
                           for i in range(i0, i1+1)])
        hidden = np.convolve(hidden.astype(float), np.ones(9), 'same') > 0   # widen: the strip is 9 px across
        c = smooth(raw); fade = np.array([w[i][3] for i in range(i0, i1+1)])
        res = {"length_px": int(i1-i0), "peak": round(float(c.max()), 1)}
        for end, idx, on in (("start", range(0, len(c)), i0 == 0), ("end", range(len(c)-1, -1, -1), i1 == len(w)-1)):
            o = c[list(idx)]; h = hidden[list(idx)]; fd = fade[list(idx)]; m = max(5, int(.45*len(o)))
            st = np.abs(np.diff(o[:m])); ok = ~(h[:m-1] | h[1:m])
            z = int(np.argmax(fd > .999)) + 60 if (fd > .999).any() else len(o)   # fade zone + 60 px
            z = min(z, len(o)); stz = np.abs(np.diff(o[:z])); okz = ~(h[:z-1] | h[1:z])
            res[end] = {"end_on_screen": bool(on), "end_level_5px": round(float(o[:5].mean()), 2),
                        "fade_zone_px": z, "max_step_fade_zone": round(float(stz[okz].max()) if okz.any() else 0., 2),
                        "max_step_fade_zone_at_px": int(np.argmax(np.where(okz, stz, 0))),
                        "max_step_outer45": round(float(st[ok].max()) if ok.any() else 0., 2),
                        "max_step_outer45_at_px": int(np.argmax(np.where(ok, st, 0))),
                        "hidden_px_outer45": int(h[:m].sum()),
                        "pass": bool((stz[okz].max() if okz.any() else 0) <= 2 and o[:5].mean() <= 3) if on else None}
        ps = [res[e]["pass"] for e in ("start", "end") if res[e]["pass"] is not None]
        res["status"] = "off frame" if not ps else ("pass" if all(ps) else "FAIL")
        fr[n] = res
    # boundary: the old hard edge. Ends of every line of a family, in order, make the oval edge (rho = 1).
    bnd = {}
    for g in ('hist', 'size'):
        names = [n for n in lines if fam(n) == g]
        for side, pick in (("start", 0), ("end", -1)):
            ends = sorted((lines[n]["pts"][pick] for n in names), key=lambda p: p[0])
            for label, shrink in (("rho1.00", 1.0), ("rho0.97", .97)):
                cx = np.mean([p[0] for p in lines[names[0]]["pts"]]); cy = np.mean([lines[n]["pts"][16][1] for n in names])
                pts = [(cx + (p[0]-cx)*shrink, cy + (p[1]-cy)*shrink, 1) for p in ends]
                w = walk(D[g], pts); lv = [p[2] for p in w if p[2] is not None]
                if len(lv) > 5:
                    s = smooth(lv)
                    bnd[f"{g}-{side}-{label}"] = {"samples": len(lv), "max_level": round(float(s.max()), 2),
                                                  "mean_level": round(float(s.mean()), 2),
                                                  "max_step": round(float(np.abs(np.diff(s)).max()), 2)}
    report[f] = {"lines": fr, "boundary": bnd}
json.dump(report, open(out, 'w'), indent=1)
for f, r in report.items():
    st = [v["status"] for v in r["lines"].values()]
    print(tag, f, {s: st.count(s) for s in set(st)})
    for n, v in r["lines"].items():
        if v["status"] == "FAIL": print("  FAIL", n, "peak", v["peak"], v["start"], v["end"])
    for k, v in r["boundary"].items(): print("  boundary", k, v)
