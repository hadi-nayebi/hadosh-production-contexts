"""Checker for the J57b look-back camera path. Pure Python, no Blender.

Usage: python3 check_camera.py [--all] [--existing]
  default      new path f2972-3236: summary + limit assertions (exit 1 on fail)
  --all        also print every frame's rotation / edge-on numbers
  --existing   also report every Unit 5 grid event on the EXISTING camera
               (u5-camera-existing.json, dumped from Direction-05-AB-base149)
Limits while the distant grid is visible (FIX-SPEC): total on-screen line
rotation <=10 deg, <=0.5 deg/frame, edge-on angle >=15 deg.
Rotation is measured three ways: vanishing-direction angle (orientation),
visible clipped grid-line angles in frame, and at-origin segment angle.
"""
import math, sys
import numpy as np
import camera_lookback as cl

def unwrap(vals):
    out = [vals[0]]
    for v in vals[1:]:
        out.append(out[-1] + ((v - out[-1] + 90) % 180 - 90))
    return out

def report(name, frames, mats, origin, limits=False, LC=0.307):
    rows = [(f, cl.metrics(mats[f], origin, LC=LC)) for f in frames]
    print(f"\n{name}  f{frames[0]}-{frames[-1]}")
    ok = True
    for ai in range(2):
        u = unwrap([r[1]['vanish'][ai] for r in rows])
        steps = [abs(u[i]-u[i-1]) for i in range(1, len(u))]
        vis = [a for r in rows for a in r[1]['visible'][ai]]
        # visible angles unwrapped against the first visible angle
        vu = [vis[0] + ((a - vis[0] + 90) % 180 - 90) for a in vis] if vis else []
        print(f"  AX{ai} vanish {u[0]:.1f}->{u[-1]:.1f} total {abs(u[-1]-u[0]):.2f} "
              f"range {max(u)-min(u):.2f} maxstep {max(steps):.3f} | "
              f"visible lines n={len(vis)}" +
              (f" range {max(vu)-min(vu):.2f} ({min(vu):.1f}..{max(vu):.1f})" if vis else ""))
        if limits:
            ok &= abs(u[-1]-u[0]) <= 10 and max(u)-min(u) <= 10
            ok &= max(steps) <= 0.5
            ok &= (not vis or max(vu)-min(vu) <= 10)
    edges = [r[1]['edge'] for r in rows]
    print(f"  edge-on min {min(edges):.1f} at f{rows[int(np.argmin(edges))][0]}, "
          f"start {edges[0]:.1f} end {edges[-1]:.1f}")
    if limits:
        ok &= min(edges) >= 15
    def _dist_off(f):   # real camera-to-origin distance and angle off the view axis
        M = mats[f]; ray = np.asarray(origin, float) - M[:3, 3]; dist = float(np.linalg.norm(ray))
        fwd = -M[:3, 2]; off = math.degrees(math.acos(max(-1., min(1., float(ray @ fwd) / dist))))
        return dist, off
    (d0, a0), (d1, a1) = _dist_off(frames[0]), _dist_off(frames[-1])
    print(f"  origin px start {np.round(rows[0][1]['px'])} end {np.round(rows[-1][1]['px'])}"
          f" view-depth {rows[0][1]['depth']:.2f}->{rows[-1][1]['depth']:.2f}"
          f" (distance {d0:.2f}->{d1:.2f} u, off-axis {a0:.1f}->{a1:.1f} deg)")
    if limits:
        print("  LIMITS:", "PASS" if ok else "FAIL")
    return ok, rows

def main():
    path = cl.build_path()
    # distant grid visible: C3 appear f2972 to leave f3123 (alpha>0)
    ok, rows = report("NEW look-back, distant grid visible (C3)",
                      list(range(2972, 3124)), path, cl.FAR, limits=True)
    # when do its lines actually leave the frame during the slide?
    last_vis = max(f for f in range(2972, 3124)
                   if any(cl.metrics(path[f], cl.FAR)['visible'][ai] for ai in range(2)))
    print(f"  distant lines last in frame f{last_vis}; alpha 0 at f3123, "
          f"turn brings FAR back only after that")
    report("NEW look-back, local grid (LM, for reference)",
           list(range(3075, 3237)), path, cl.O, LC=0.0404)
    # landing exactness vs existing Unit 6 start pose
    F = cl._existing()
    dpos = np.linalg.norm(path[3236][:3, 3] - F[3236][:3, 3])
    D = path[3236][:3, :3].T @ F[3236][:3, :3]
    dang = math.degrees(math.acos(max(-1, min(1, (np.trace(D)-1)/2))))
    print(f"\n  landing f3236 vs existing: pos diff {dpos:.2e} u, orient diff {dang:.2e} deg")
    ok &= dpos < 1e-6 and dang < 1e-4
    # hub stays in frame through the turn?
    px = [cl.project(path[f], cl.O)[0] for f in range(2984, 3237)]
    print(f"  hub O px x {min(p[0] for p in px):.0f}..{max(p[0] for p in px):.0f}, "
          f"y {min(p[1] for p in px):.0f}..{max(p[1] for p in px):.0f} (frame 1280x720)")
    if '--all' in sys.argv:
        print("\nframe  vanishAX0 vanishAX1  edge  FARpx        Opx")
        prev = None
        for f in range(2972, 3237):
            m = cl.metrics(path[f], cl.FAR); mo = cl.metrics(path[f], cl.O)
            print(f"{f}  {m['vanish'][0]:8.2f} {m['vanish'][1]:8.2f}  {m['edge']:5.1f}  "
                  f"{np.round(m['px'])}  {np.round(mo['px'])}")
    if '--existing' in sys.argv:
        print("\n=== EXISTING camera, every Unit 5 grid event ===")
        Wn = cl.WINDOWS   # A00r: windows derived on the fixed map when CAM_JSON is the fixed-base dump
        c1 = (Wn['C1']['appear'], Wn['C1']['leave']) if Wn else (1458, 1650)
        c2 = (Wn['C2']['appear'], Wn['C2']['leave']) if Wn else (1989, 2353)
        print("camera:", cl.CAM_JSON.name, "| windows:", "derived (u5-windows-v7fixed.json)" if Wn else "J57/A14 constants")
        for name, f0, f1, org, LC in [
                ("A1 local", 186, 334, cl.O, 0.0404), ("A2 local", 748, 880, cl.O, 0.0404),   # A12 spans (g3 derives them)
                ("C1 distant", c1[0], c1[1], cl.FAR, 0.307), ("B local bend", 1744, 2019, cl.O, 0.0172),
                ("C2 distant", c2[0], c2[1], cl.FAR, 0.307), ("C3 distant", 2972, 3123, cl.FAR, 0.307),
                ("LM local", 3075, 3236, cl.O, 0.0404)]:
            report(name, list(range(f0, f1+1)), F, org,
                   limits=('distant' in name), LC=LC)
    print("\nOVERALL:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)

if __name__ == '__main__':
    main()
