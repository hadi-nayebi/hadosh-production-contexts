#!/usr/bin/env python3
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# reuse explore pieces by exec up to judge_with def (it runs searches; instead copy minimal via import of prove)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in ("unit4-build", "kit", "unit3-build", "work/u4-c1-g11-fix"):
    sys.path.insert(0, os.path.join(ROOT, p))
import arrow_layer as AL
import prove_g11 as P
NF = 680
cfg, meta, mw, pres, col, ch, d, vmeta, vmw, vd, bboxes = P.load()
SPEC = os.path.join(ROOT, "unit4-build/spec")
arrows = json.load(open(os.path.join(SPEC, "arrows.json")))
bmap = {r["boat"]: r for r in json.load(open(os.path.join(SPEC, "boats_map.json")))["boats"]}
items = {i["id"]: i for i in arrows["map_arrows"]["items"]}
PLAN = {p["id"]: p for p in AL.plan_arrows(arrows, json.load(open(os.path.join(SPEC, "boats_map.json"))), [0.1, -0.58, 0.1442])}
fill = json.load(open(os.path.join(ROOT, "unit4-build/spec-g11-fill.json")))
tipz_old = {}
for e in fill["entries"]:
    if e["op"] == "set_arrows_item_field":
        k = e["value"]["keys"]
        tipz_old[e["select"]["id"]] = np.interp(np.arange(1, NF + 1), [x[0] for x in k], [x[1] for x in k])

def corrected(tzm):
    corr = {}
    for b in cfg["boats"]:
        hub_z = float(mw[612, d.idx[f"Vector | {b}"], 2, 3]); length = items[b]["length"]; hl = PLAN[b]["head_len"]
        tz = tzm[b].copy()
        for _ in range(8):
            L = np.sqrt(length ** 2 + (tz - hub_z) ** 2)
            tz = hub_z + (tzm[b] - hub_z) * L / np.maximum(L - hl, 1e-9)
        corr[b] = tz
    return corr

def head_pos(tzm):
    out = {}
    for b in cfg["boats"]:
        hub = np.array(mw[:NF, d.idx[f"Vector | {b}"], :3, 3], dtype=np.float64)
        gen = np.array(mw[:NF, d.idx[f"Head | {b}"], :3, 3], dtype=np.float64)
        ang = math.radians(bmap[b]["angle_deg"]); length = items[b]["length"]; hl = PLAN[b]["head_len"]
        dirxy = np.array([math.cos(ang), math.sin(ang)])
        tip = np.zeros((NF, 3)); tip[:, 0] = hub[:, 0] + dirxy[0] * length; tip[:, 1] = hub[:, 1] + dirxy[1] * length; tip[:, 2] = tzm[b]
        v = tip - hub; L = np.linalg.norm(v, axis=1)
        rel = gen - hub; q = (rel[:, 0] * dirxy[0] + rel[:, 1] * dirxy[1]) / (length - hl)
        out[b] = hub + (q * (L - hl))[:, None] * (v / L[:, None])
    return out

def judge_with(pos):
    j = P.Judge(cfg, meta, mw, ch, d, bboxes)
    chans = list(meta["channels"])
    lens = np.asarray(ch[:NF, chans.index("camera|lens")], dtype=np.float64)
    sensor = np.asarray(ch[:NF, chans.index("camera|sensor_width")], dtype=np.float64)
    j.points = [(pk, kind, pn, *(P.project(j.cam, lens, sensor, pos[pk])[::-1][::-1] if kind == "Head" else (px, valid))) if False else
                (pk, kind, pn, P.project(j.cam, lens, sensor, pos[pk])[0] if kind == "Head" else px,
                 (valid & P.project(j.cam, lens, sensor, pos[pk])[1]) if kind == "Head" else valid)
                for pk, kind, pn, px, valid in j.points]
    return j

corr = corrected(tipz_old)
pos = head_pos(corr)
j = judge_with(pos)
# diagnostics houseboat pairs at old offset
pairs, rect, valid = j.pairs("houseboat", (0.0, -0.011))
for pn, row in sorted(pairs.items(), key=lambda kv: min(v[0] for v in kv[1].values()))[:8]:
    print("HB pair", pn, {k: (round(v[0], 1), v[1]) for k, v in row.items()})
    px = [p[3] for p in j.points if p[2] == pn][0]
    for cls, (gap, fr) in row.items():
        print("  ", cls, "f", fr, "rect", np.round(rect[fr - 1], 1), "point", np.round(px[fr - 1], 1),
              "headz", round(float(pos[pn.split(' | ')[1]][fr - 1, 2]), 3) if pn.startswith("Head") else "")
# best achievable constant offset (relaxed): maximise min(settled, moving), and with margin>=4 / settled>=8 moving>=8
best = []
for ix in range(-60, 61):
    for iy in range(-60, 61):
        off = (ix * 0.02, iy * 0.02)
        s, mv, margin, _ = j.score("houseboat", off)
        best.append((min(s, mv), s, mv, margin, off))
best.sort(reverse=True)
print("HB best min(s,mv) offsets:", [(round(a,1), round(b,1), round(c,1), round(dd,1), e) for a,b,c,dd,e in best[:8]])
ok = [x for x in best if x[1] >= 8 and x[2] >= 8]
print("HB offsets settled>=8 moving>=8 (any margin):", len(ok), [(round(a,1),round(b,1),round(c,1),round(dd,1),e) for a,b,c,dd,e in ok[:8]])
okm = [x for x in ok if x[3] >= 4]
print("HB offsets +margin>=4:", len(okm), okm[:3])
# tip_z variants: scale dz, time shift earlier (all boats, corrected semantics: head_z target transformed)
hub_z = 0.1442
for label, fn in [
    ("dz x1.25", lambda z: hub_z + (z - hub_z) * 1.25),
    ("dz x1.5", lambda z: hub_z + (z - hub_z) * 1.5),
    ("dz x2", lambda z: hub_z + (z - hub_z) * 2.0),
    ("shift -30f", lambda z: np.concatenate([z[30:], np.repeat(z[-1], 30)])),
    ("shift -60f", lambda z: np.concatenate([z[60:], np.repeat(z[-1], 60)])),
    ("shift -120f", lambda z: np.concatenate([z[120:], np.repeat(z[-1], 120)])),
]:
    tzm = corrected({b: fn(tipz_old[b]) for b in cfg["boats"]})
    jj = judge_with(head_pos(tzm))
    print(label, "HB old-off", [round(x,1) for x in jj.score("houseboat", (0.0,-0.011))[:3]],
          "SB old-off", [round(x,1) for x in jj.score("speedboat", (0.211,-0.093))[:3]])
print("EXPLORE2 DONE")
