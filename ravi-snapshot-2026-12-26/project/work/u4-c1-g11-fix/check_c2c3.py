#!/usr/bin/env python3
"""C2/C3 consistency: spec Word/Head/Map pin channels end <=f633, so card/head/pin
XY are static after C1; design head z follows v3 z(t) to f1962. Judge G11 pairs
for the two moved cards f681-1962 with v3 camera/lens + v3 drawn patterns,
GEN static XY (f680) + offsets from offsets.json. Approximation stated in README:
GEN camera rig = v3 pose (camera fill), GEN presence in C2/C3 not yet built."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prove_g11 as P
import gate_u4_gen as G

cfg, meta, mw, pres, col, ch, d, vmeta, vmw, vd, bboxes = P.load()
offsets = {k: tuple(v) for k, v in json.load(open(os.path.join(P.HERE, "offsets.json"))).items()}
frames = np.arange(681, 1963)
vchans = list(vmeta["channels"])
# v3 dump in dump-gen-c01 has no ch? check
print("v3 channels camera lens present:", "camera|lens" in vchans)
# load v3 ch via gate loader directly
_, _, _, _, vch = G.load_dump(os.path.join(P.ROOT, "unit4-build/dump-gen-c01"), "v3")
cam = np.asarray(vmw[680:1962, vd.idx[vmeta["camera_key_exact"]]], dtype=np.float64)
lens = np.asarray(vch[680:1962, vchans.index("camera|lens")], dtype=np.float64)
sensor = np.asarray(vch[680:1962, vchans.index("camera|sensor_width")], dtype=np.float64)
mw680 = np.asarray(mw[679], dtype=np.float64)
for boat in P.CARDS:
    cn = "Rim | " + boat
    lo3, hi3 = [np.array(v) for v in bboxes[cn]]
    corners = np.array([[x, y, z] for x in (lo3[0], hi3[0]) for y in (lo3[1], hi3[1]) for z in (lo3[2], hi3[2])])
    cmw = mw680[d.idx[cn]]
    world = corners @ cmw[:, :3].T + cmw[:, 3] + np.array([offsets[boat][0], offsets[boat][1], 0.0])
    rects, centres, rvalid = [], [], []
    for i in range(len(frames)):
        px, valid = P.project(cam[i:i+1], lens[i:i+1], sensor[i:i+1], world)
        rects.append([px[:,0].min(), px[:,1].min(), px[:,0].max(), px[:,1].max()])
        centres.append(px.mean(axis=0)); rvalid.append(bool(valid.all()))
    rects, centres, rvalid = np.array(rects), np.array(centres), np.array(rvalid)
    print(boat, 'rect projectable frames', int(rvalid.sum()))
    speed = np.zeros(len(frames)); speed[1:] = np.linalg.norm(centres[1:]-centres[:-1], axis=1)
    drawn_card = vd.drawn(cn)[680:1962]
    print(boat, "card drawn C2C3 frames", int(drawn_card.sum()), "of", len(frames),
          "rect f681", np.round(rects[0]).astype(int), "f1962", np.round(rects[-1]).astype(int))
    worst = []
    for b in cfg["boats"]:
        for kind in ("Head", "Map pin"):
            pn = f"{kind} | {b}"
            if kind == "Map pin" and b == boat: continue
            pts = np.tile(mw680[d.idx[pn], :, 3], (len(frames), 1))
            if kind == "Head":
                pts[:, 2] = np.asarray(vmw[680:1962, vd.idx[pn], 2, 3], dtype=np.float64)
            px, valid = P.project(cam, lens, sensor, pts)
            m = valid & rvalid & drawn_card & vd.drawn(pn)[680:1962]
            if not m.any(): continue
            dx = np.maximum(np.maximum(rects[:,0]-px[:,0], px[:,0]-rects[:,2]), 0.0)
            dy = np.maximum(np.maximum(rects[:,1]-px[:,1], px[:,1]-rects[:,3]), 0.0)
            gap = np.hypot(dx, dy)
            inside = (dx==0)&(dy==0)
            gap[inside] = -np.minimum(np.minimum(px[inside,0]-rects[inside,0], rects[inside,2]-px[inside,0]),
                                      np.minimum(px[inside,1]-rects[inside,1], rects[inside,3]-px[inside,1]))
            for cls, cmask in (("settled", m & (speed<=2.0)), ("moving", m & (speed>2.0))):
                if cmask.any():
                    i = int(np.argmin(np.where(cmask, gap, np.inf)))
                    worst.append((float(gap[i]), pn, cls, int(frames[i])))
    worst.sort()
    print(boat, "worst C2C3 pairs", [(round(w[0],1), w[1], w[2], w[3]) for w in worst[:5]])
    assert worst and worst[0][0] >= 8.0, worst[:3]
print("C2C3 OK")
