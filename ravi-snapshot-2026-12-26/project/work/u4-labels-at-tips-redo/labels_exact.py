#!/usr/bin/env python3
"""U4-LABELS-AT-TIPS-REDO exact geometry points.

ONE geometry = G11 redo head-origin datum
(work/u4-c1-g11-fix-redo/geometry.py, fill unit4-build/spec-g11-fill.json):
  hub = plan tail; dir = boats_map angle; length = item length;
  head_len = plan_arrows head_len (kit standard x overlap shrink);
  q(t) = GEN Head XY radial distance from hub / (length-head_len)
         (f1-680 dump-gen-c01, f681-1298 dump-gen-c02, static f1298 after);
  head_z(t) = piecewise LINEAR interpolation of the G11 fill head_z keys,
         constant outside (keys read from the fill entries, not refit);
  Head origin H(t) = (hub.xy + dir*q*(length-head_len), head_z(t));
  axis u = normalize(H-hub); tip T = H + head_len*u (settled scales 1).
Map pin points and card rects/camera/drawn as in the first labels job
(labels_common.Basis: GEN C1/C2 + static/v3 C3, G11 card offsets), so the
only changed input vs the hybrid proof is the Head point itself:
hybrid was GEN XY + v3 raw head z; exact is formula XY + linear head_z.
"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "work/u4-labels-at-tips"))
sys.path.insert(0, os.path.join(ROOT, "work/u4-c1-g11-fix-redo"))
sys.path.insert(0, os.path.join(ROOT, "unit4-build"))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import labels_common as C
import gate_u4_gen as G
import arrow_layer as AL

NF = C.NF


def plan_and_keys():
    spec = os.path.join(ROOT, "unit4-build/spec")
    arrows = json.load(open(os.path.join(spec, "arrows.json")))
    boats_map = json.load(open(os.path.join(spec, "boats_map.json")))
    cfg = G.config(spec)
    plans = {p["id"]: p for p in AL.plan_arrows(arrows, boats_map, cfg["hub"])}
    items = {i["id"]: i for i in arrows["map_arrows"]["items"]}
    bmap = {r["boat"]: r for r in boats_map["boats"]}
    fill = json.load(open(os.path.join(ROOT, "unit4-build/spec-g11-fill.json")))
    assert fill["job"] == "U4-C1-G11-FIX-REDO", fill["job"]
    keys = {}
    for e in fill["entries"]:
        if e["op"] == "set_arrows_item_field" and e["field"] == "head_z":
            v = e["value"]
            assert v["interpolation"] == "linear", (e["select"], v.get("interpolation"))
            keys[e["select"]["id"]] = v["keys"]
    assert sorted(keys) == sorted(C.BOATS), sorted(keys)
    return cfg, items, bmap, plans, keys


class Exact:
    def __init__(self):
        self.basis = C.Basis()
        cfg, items, bmap, plans, keys = plan_and_keys()
        self.cfg, self.items, self.bmap, self.plans, self.keys = cfg, items, bmap, plans, keys
        hub = np.array(cfg["hub"], dtype=np.float64)
        self.hub = hub
        frames = np.arange(1, NF + 1, dtype=np.float64)
        self.q, self.head_z, self.H, self.tip = {}, {}, {}, {}
        self.max_xy_diff = 0.0
        self.max_perp = 0.0
        self.max_z_vs_v3 = 0.0
        for b in C.BOATS:
            gen_xy = self.basis.world(f"Head | {b}")[:, :2, 3].copy()
            ang = math.radians(bmap[b]["angle_deg"])
            dirxy = np.array([math.cos(ang), math.sin(ang)])
            rel = gen_xy - hub[:2]
            radial = rel @ dirxy
            perp = rel @ np.array([-dirxy[1], dirxy[0]])
            denom = items[b]["length"] - plans[b]["head_len"]
            q = radial / denom
            hz = np.interp(frames, [k[0] for k in keys[b]], [k[1] for k in keys[b]])
            H = np.zeros((NF, 3))
            H[:, 0] = hub[0] + dirxy[0] * q * denom
            H[:, 1] = hub[1] + dirxy[1] * q * denom
            H[:, 2] = hz
            u = H - hub
            u = u / np.linalg.norm(u, axis=1, keepdims=True)
            self.q[b], self.head_z[b], self.H[b] = q, hz, H
            self.tip[b] = H + plans[b]["head_len"] * u
            self.max_xy_diff = max(self.max_xy_diff,
                                   float(np.abs(H[:, :2] - gen_xy).max()))
            self.max_perp = max(self.max_perp, float(np.abs(perp).max()))
            v3z = self.basis._v3[1][:NF, self.basis._v3[5].idx[f"Head | {b}"], 2, 3]
            self.max_z_vs_v3 = max(self.max_z_vs_v3, float(np.abs(hz - v3z).max()))

    def points(self, mode="exact"):
        """[(boat, kind, name, px, valid)] every Head/Map pin.
        mode exact: H(t) formula. mode tilt (known-bad): old declared tilt,
        tip=(hub.xy+dir*length, head_z linear), Head inset head_len at q.
        mode hybrid: first job's GEN XY + v3 raw head z (for diff table)."""
        out = []
        for b in C.BOATS:
            for kind in ("Head", "Map pin"):
                n = f"{kind} | {b}"
                if kind == "Map pin" or mode == "hybrid":
                    px, valid = self.basis.point_px(n)
                else:
                    if mode == "exact":
                        pts = self.H[b]
                    elif mode == "tilt":
                        ang = math.radians(self.bmap[b]["angle_deg"])
                        tip = np.zeros((NF, 3))
                        tip[:, 0] = self.hub[0] + math.cos(ang) * self.items[b]["length"]
                        tip[:, 1] = self.hub[1] + math.sin(ang) * self.items[b]["length"]
                        tip[:, 2] = self.head_z[b]
                        v = tip - self.hub
                        L = np.linalg.norm(v, axis=1)
                        pts = self.hub + (self.q[b] * (L - self.plans[b]["head_len"]))[:, None] \
                            * (v / L[:, None])
                    else:
                        raise ValueError(mode)
                    px, valid = C.project(self.basis.cam, self.basis.lens,
                                          self.basis.sensor, pts)
                    valid = valid & self.basis.drawn(n)
                out.append((b, kind, n, px, valid))
        return out
