#!/usr/bin/env python3
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in ("unit4-build", "kit", "unit3-build", "work/u4-c1-g11-fix"):
    sys.path.insert(0, os.path.join(ROOT, p))
import gate_u4_gen as G
import arrow_layer as AL
import prove_g11 as P
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "explore2.py")).read().split("corr = corrected")[0].split("def judge_with")[0])
# defines cfg..tipz_old, corrected, head_pos ; now judge_with clean
def judge_with(pos):
    j = P.Judge(cfg, meta, mw, ch, d, bboxes)
    chans = list(meta["channels"])
    lens = np.asarray(ch[:NF, chans.index("camera|lens")], dtype=np.float64)
    sensor = np.asarray(ch[:NF, chans.index("camera|sensor_width")], dtype=np.float64)
    pts = []
    for pk, kind, pn, px, valid in j.points:
        if kind == "Head":
            px, v2 = P.project(j.cam, lens, sensor, pos[pk]); valid = valid & v2
        pts.append((pk, kind, pn, px, valid))
    j.points = pts
    return j

def score_offarray(j, boat, offarr):
    # offarr (NF,2); replicate Judge.pairs with time-varying offset
    world = j.corners_world[boat] + np.stack([offarr[:,0], offarr[:,1], np.zeros(NF)], axis=1)[:, None, :]
    rel = np.einsum("fij,fcj->fci", j.inv[:, :3, :3], world) + j.inv[:, None, :3, 3]
    depth = -rel[:, :, 2]
    px = np.stack([640.0 + j.fpx * rel[:, :, 0] / depth, 360.0 - j.fpx * rel[:, :, 1] / depth], axis=2)
    valid = (depth > 0.1).all(axis=1) & j.drawn[boat]
    rect = np.stack([px[:,:,0].min(1), px[:,:,1].min(1), px[:,:,0].max(1), px[:,:,1].max(1)], axis=1)
    centre = px.mean(axis=1); speed = np.zeros(NF); speed[1:] = np.linalg.norm(centre[1:]-centre[:-1], axis=1); speed[1:][~valid[:-1]] = 0.0
    moving = speed > G.limits()["moving_px"]
    worst_s, worst_m, arg = 999, 999, {}
    for pk, kind, pn, ppx, pvalid in j.points:
        if kind == "Map pin" and pk == boat: continue
        m = valid & pvalid
        if not m.any(): continue
        dx = np.maximum(np.maximum(rect[:,0]-ppx[:,0], ppx[:,0]-rect[:,2]), 0.0)
        dy = np.maximum(np.maximum(rect[:,1]-ppx[:,1], ppx[:,1]-rect[:,3]), 0.0)
        gap = np.hypot(dx, dy); inside = (dx==0)&(dy==0)
        gap[inside] = -np.minimum(np.minimum(ppx[inside,0]-rect[inside,0], rect[inside,2]-ppx[inside,0]),
                                  np.minimum(ppx[inside,1]-rect[inside,1], rect[inside,3]-ppx[inside,1]))
        for cls, cmask in (("settled", m & ~moving), ("moving", m & moving)):
            if cmask.any():
                i = int(np.argmin(np.where(cmask, gap, np.inf)))
                if cls=="settled" and gap[i] < worst_s: worst_s, arg["s"] = float(gap[i]), (pn, i+1)
                if cls=="moving" and gap[i] < worst_m: worst_m, arg["m"] = float(gap[i]), (pn, i+1)
    r = rect[valid]
    margin = float(min(r[:,0].min(), r[:,1].min(), 1280-r[:,2].max(), 720-r[:,3].max()))
    return worst_s, worst_m, margin, arg

def bump(t0, t1, r0, r1):
    f = np.arange(1, NF+1, dtype=float); w = np.zeros(NF)
    def ss(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
    w = ss((f-t0)/max(r0,1)) * (1-ss((f-t1)/max(r1,1)))
    return w

for label, tzm in (("OLD tip datum", tipz_old), ("CORRECTED head z", corrected(tipz_old))):
    j = judge_with(head_pos(tzm))
    # trireme card: Judge only built CARDS corners; check via score if trireme in corners
    print(label, "judge cards", list(j.corners_world))
    # smallest constant HB offset settled>=8 moving>=8 margin>=4, grid 0.02 +-1.2
    cand = []
    for ix in range(-60, 61):
        for iy in range(-60, 61):
            off = (ix*0.02, iy*0.02); s, mv, margin, _ = j.score("houseboat", off)
            if s >= 8 and mv >= 8 and margin >= 4:
                cand.append((math.hypot(*off), off, round(s,1), round(mv,1), round(margin,1)))
    cand.sort(); print(label, "HB const candidates", len(cand), cand[:5])
    # ramp search
    base = np.array([0.0, -0.011])
    best = []
    for angd in range(0, 360, 15):
        dirv = np.array([math.cos(math.radians(angd)), math.sin(math.radians(angd))])
        for amp in np.arange(0.05, 0.55, 0.05):
            for (t0,t1,r0,r1) in ((130,240,40,40),(150,240,30,40),(120,260,50,50),(160,230,20,30)):
                offarr = base + (amp*bump(t0,t1,r0,r1))[:,None]*dirv[None,:]
                s, mv, margin, arg = score_offarray(j, "houseboat", offarr)
                if s >= 10 and mv >= 8 and margin >= 4:
                    best.append((round(float(amp),2), angd, (t0,t1,r0,r1), round(s,1), round(mv,1), round(margin,1), arg))
    best.sort(); print(label, "HB ramp candidates", len(best), best[:8])
print("EXPLORE4 DONE")
