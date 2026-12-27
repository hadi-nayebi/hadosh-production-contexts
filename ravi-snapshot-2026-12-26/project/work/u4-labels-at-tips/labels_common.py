#!/usr/bin/env python3
"""U4-LABELS-AT-TIPS shared geometry.

Basis (all evaluated dumps, no Blender): GEN C1 dump-gen-c01 f1-680 +
GEN C2 dump-gen-c02 f681-1298 + static GEN f1298 positions with v3
camera/presence f1299-1962 (C3 not built; spec Word/Head/Map pin XY
static after f633 per U4-C1-G11-FIX). Heads use the G11 design: GEN XY
+ v3 evaluated head Z (tip rises to speed height). Cards houseboat/
speedboat carry the G11 offsets. Rim bbox rects vs Head/Map pin origins,
gate G11 geometry (gate_u4_gen limits: clear 8px, moving >2px/frame).
"""
import json, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in ("unit4-build", "kit", "unit3-build"):
    sys.path.insert(0, os.path.join(ROOT, p))
import gate_u4_gen as G

HERE = os.path.dirname(os.path.abspath(__file__))
NF = 1962
BOATS = ["galleon", "yacht", "runabout", "canoe", "kayak", "coracle",
         "longship", "trireme", "carrack", "hovercraft", "houseboat",
         "speedboat", "cutter"]
G11_OFF = {"houseboat": (0.0, -0.011, 0.0), "speedboat": (0.211, -0.093, 0.0)}
BLENDS = [os.path.join(ROOT, "unit4-build/Picture-04-GEN-c01.blend"),
          os.path.join(ROOT, "unit4-build/assets/u4_props.blend")]


def project(cam, lens, sensor, pts):
    """cam (nf,3,4), pts (nf,3) or (nf,n,3) -> px same leading shape, valid."""
    nf = cam.shape[0]
    cm = np.zeros((nf, 4, 4)); cm[:, :3, :] = cam; cm[:, 3, 3] = 1.0
    inv = np.linalg.inv(cm)
    fpx = lens / sensor * 1280.0
    if pts.ndim == 2:
        rel = np.einsum("fij,fj->fi", inv[:, :3, :3], pts) + inv[:, :3, 3]
        depth = -rel[:, 2]
        px = np.stack([640.0 + fpx * rel[:, 0] / depth,
                       360.0 - fpx * rel[:, 1] / depth], axis=1)
        return px, depth > 0.1
    rel = np.einsum("fij,fnj->fni", inv[:, :3, :3], pts) + inv[:, None, :3, 3]
    depth = -rel[:, :, 2]
    px = np.stack([640.0 + fpx[:, None] * rel[:, :, 0] / depth,
                   360.0 - fpx[:, None] * rel[:, :, 1] / depth], axis=2)
    return px, (depth > 0.1).all(axis=1)


class Basis:
    def __init__(self):
        cfg = G.config(os.path.join(ROOT, "unit4-build/spec"))
        assert sorted(cfg["boats"]) == sorted(BOATS), cfg["boats"]
        self.cfg = cfg
        dumps = {}
        for dd, tag in (("dump-gen-c01", "gen"), ("dump-gen-c02", "gen"),
                        ("dump-gen-c01", "v3")):
            meta, mw, pres, col, ch = G.load_dump(os.path.join(ROOT, "unit4-build", dd), tag)
            dumps[(dd, tag)] = (meta, mw, pres, col, ch, G.Dump(meta, mw, pres, col, ch))
        self.dumps = dumps
        g1 = dumps[("dump-gen-c01", "gen")]; g2 = dumps[("dump-gen-c02", "gen")]
        v3 = dumps[("dump-gen-c01", "v3")]
        # unified per-frame camera / lens / sensor / presence source
        self.cam = np.zeros((NF, 3, 4)); self.lens = np.zeros(NF); self.sensor = np.zeros(NF)
        for (meta, mw, pres, col, ch, d), lo, hi in ((g1, 1, 680), (g2, 681, 1298), (v3, 1299, NF)):
            chans = list(meta["channels"])
            a, b = lo - d.f0, hi - d.f0 + 1
            self.cam[lo - 1:hi] = mw[a:b, d.idx[meta["camera_key_exact"]]]
            self.lens[lo - 1:hi] = ch[a:b, chans.index("camera|lens")]
            self.sensor[lo - 1:hi] = ch[a:b, chans.index("camera|sensor_width")]
        self._g1, self._g2, self._v3 = g1, g2, v3
        names = ["Rim | " + b for b in BOATS]
        cache = os.path.join(HERE, "bboxes.json")
        if os.path.exists(cache):
            self.bboxes = {k: [list(v[0]), list(v[1])]
                           for k, v in json.load(open(cache)).items()}
        else:
            self.bboxes = G.bboxes_from_blends(BLENDS, names)
            json.dump(self.bboxes, open(cache, "w"))
        assert set(self.bboxes) == set(names), (set(names) - set(self.bboxes))

    def world(self, name):
        """(NF,3,4) world matrices: GEN c01/c02, static after f1298.
        Head z replaced by v3 evaluated z (G11 rise) for every frame."""
        g1, g2 = self._g1, self._g2
        out = np.zeros((NF, 3, 4))
        out[:680] = g1[1][:680, g1[5].idx[name]]
        a = 681 - g2[5].f0; b = 1298 - g2[5].f0 + 1
        out[680:1298] = g2[1][a:b, g2[5].idx[name]]
        out[1298:] = out[1297]
        if name.startswith("Head | "):
            v3 = self._v3
            out[:, 2, 3] = v3[1][:NF, v3[5].idx[name], 2, 3]
        return out

    def drawn(self, name):
        g1, g2, v3 = self._g1, self._g2, self._v3
        out = np.zeros(NF, dtype=bool)
        out[:680] = g1[5].drawn(name)[:680]
        a = 681 - g2[5].f0; b = 1298 - g2[5].f0 + 1
        out[680:1298] = g2[5].drawn(name)[a:b]
        out[1298:] = v3[5].drawn(name)[1298:NF]
        return out

    def point_px(self, name, off=(0.0, 0.0, 0.0)):
        pts = self.world(name)[:, :, 3] + np.array(off)
        px, valid = project(self.cam, self.lens, self.sensor, pts)
        return px, valid & self.drawn(name)

    def card_corners_world(self, boat, off=(0.0, 0.0, 0.0)):
        """Rim bbox corners (NF,8,3) with G11 offset + off applied.
        off may be (3,) constant or (NF,3) per-frame."""
        cn = "Rim | " + boat
        lo3, hi3 = [np.array(v) for v in self.bboxes[cn]]
        corners = np.array([[x, y, z] for x in (lo3[0], hi3[0])
                            for y in (lo3[1], hi3[1]) for z in (lo3[2], hi3[2])])
        mw = self.world(cn)
        world = np.einsum("cj,fij->fci", corners, mw[:, :, :3]) + mw[:, None, :, 3]
        total = np.array(G11_OFF.get(boat, (0.0, 0.0, 0.0))) + np.asarray(off, dtype=float)
        if total.ndim == 1:
            world = world + total
        else:
            world = world + total[:, None, :]
        return world

    def card_rect(self, boat, off=(0.0, 0.0, 0.0)):
        world = self.card_corners_world(boat, off)
        px, valid = project(self.cam, self.lens, self.sensor, world)
        rect = np.stack([px[:, :, 0].min(1), px[:, :, 1].min(1),
                         px[:, :, 0].max(1), px[:, :, 1].max(1)], axis=1)
        centre = px.mean(axis=1)
        valid = valid & self.drawn("Rim | " + boat)
        speed = np.zeros(NF)
        speed[1:] = np.linalg.norm(centre[1:] - centre[:-1], axis=1)
        speed[1:][~valid[:-1]] = 0.0
        return rect, centre, valid, speed

    def points(self):
        """[(boat, kind, name, px, valid)] every Head/Map pin, G11 heads."""
        out = []
        for b in BOATS:
            for kind in ("Head", "Map pin"):
                n = f"{kind} | {b}"
                px, valid = self.point_px(n)
                out.append((b, kind, n, px, valid))
        return out


def gap_rect_point(rect, px):
    dx = np.maximum(np.maximum(rect[:, 0] - px[:, 0], px[:, 0] - rect[:, 2]), 0.0)
    dy = np.maximum(np.maximum(rect[:, 1] - px[:, 1], px[:, 1] - rect[:, 3]), 0.0)
    gap = np.hypot(dx, dy)
    inside = (dx == 0.0) & (dy == 0.0)
    if inside.any():
        gap[inside] = -np.minimum(
            np.minimum(px[inside, 0] - rect[inside, 0], rect[inside, 2] - px[inside, 0]),
            np.minimum(px[inside, 1] - rect[inside, 1], rect[inside, 3] - px[inside, 1]))
    return gap


def judge_card(basis, boat, off, points):
    """Worst gap per point, settled/moving classes (gate G11 classes).
    Own Map pin judged too (label at tip must clear its own head/pin)."""
    rect, centre, valid, speed = basis.card_rect(boat, off)
    moving = speed > G.limits()["moving_px"]
    out = {}
    for pk, kind, pn, px, pvalid in points:
        m = valid & pvalid
        if not m.any():
            continue
        gap = gap_rect_point(rect, px)
        row = {}
        for cls, cmask in (("settled", m & ~moving), ("moving", m & moving)):
            if cmask.any():
                i = int(np.argmin(np.where(cmask, gap, np.inf)))
                row[cls] = (float(gap[i]), i + 1)
        out[pn] = row
    return out, rect, centre, valid, speed


def worst(pairs):
    s = min((v["settled"][0] for v in pairs.values() if "settled" in v), default=999.0)
    mv = min((v["moving"][0] for v in pairs.values() if "moving" in v), default=999.0)
    return s, mv


def ramp(boat):
    """Offset/scale ramp per frame matching the fill's channel edits:
    11 static boats step at f21 (hidden f17-enter, CONSTANT location keys);
    houseboat/speedboat linear over their existing settle segment f526-613
    (LINEAR keys, endpoints only)."""
    r = np.zeros(NF)
    if boat in ("houseboat", "speedboat"):
        f = np.arange(1, NF + 1)
        r = np.clip((f - 526) / (613 - 526), 0.0, 1.0)
    else:
        r[20:] = 1.0
    return r


def anchor(basis, boat, frame=680):
    """Arrow tip datum: pin XY, z = max(pin z, risen head z)
    (speedboat pin stays at tray datum z0.12, its head rises to 2.33)."""
    i = frame - 1
    pin = basis.world(f"Map pin | {boat}")[i, :, 3].copy()
    head = basis.world(f"Head | {boat}")[i, :, 3]
    pin[2] = max(pin[2], head[2])
    return pin


def depth_of(basis, pts, frame=680):
    i = frame - 1
    cm = np.zeros((1, 4, 4)); cm[0, :3, :] = basis.cam[i]; cm[0, 3, 3] = 1.0
    inv = np.linalg.inv(cm)
    rel = inv[0, :3, :3] @ np.asarray(pts, dtype=float) + inv[0, :3, 3]
    return float(-rel[2])


def design_corners(basis, boat, off_final, s_final):
    """Rim corners (NF,8,3) under G11 + ramped offset/scale design.
    corner' = W+G11+r*off + (1+r*(s-1))*(corner-W), W = Word origin."""
    cn = "Rim | " + boat
    lo3, hi3 = [np.array(v) for v in basis.bboxes[cn]]
    corners = np.array([[x, y, z] for x in (lo3[0], hi3[0])
                        for y in (lo3[1], hi3[1]) for z in (lo3[2], hi3[2])])
    mw = basis.world(cn)
    raw = np.einsum("cj,fij->fci", corners, mw[:, :, :3]) + mw[:, None, :, 3]
    W = basis.world("Word | " + boat)[:, :, 3]
    g11 = np.array(G11_OFF.get(boat, (0.0, 0.0, 0.0)))
    r = ramp(boat)
    off_t = r[:, None] * np.asarray(off_final, dtype=float)[None, :]
    s_t = 1.0 + r * (s_final - 1.0)
    return (W + g11 + off_t)[:, None, :] + s_t[:, None, None] * (raw - W[:, None, :])


def design_rect(basis, boat, off_final, s_final):
    world = design_corners(basis, boat, off_final, s_final)
    px, valid = project(basis.cam, basis.lens, basis.sensor, world)
    rect = np.stack([px[:, :, 0].min(1), px[:, :, 1].min(1),
                     px[:, :, 0].max(1), px[:, :, 1].max(1)], axis=1)
    centre = px.mean(axis=1)
    valid = valid & basis.drawn("Rim | " + boat)
    speed = np.zeros(NF)
    speed[1:] = np.linalg.norm(centre[1:] - centre[:-1], axis=1)
    speed[1:][~valid[:-1]] = 0.0
    return rect, centre, valid, speed


def in_frame_point(px):
    return (px[:, 0] >= 0) & (px[:, 0] <= 1280) & (px[:, 1] >= 0) & (px[:, 1] <= 720)


def rect_intersects(rect):
    return (rect[:, 2] >= 0) & (rect[:, 0] <= 1280) & (rect[:, 3] >= 0) & (rect[:, 1] <= 720)


def judge_rect(rect, valid, speed, points):
    """Worst gap per point, settled/moving, viewer-visible frames only
    (point in frame and rect intersects frame)."""
    moving = speed > G.limits()["moving_px"]
    base = valid & rect_intersects(rect)
    out = {}
    for pk, kind, pn, px, pvalid in points:
        m = base & pvalid & in_frame_point(px)
        if not m.any():
            continue
        gap = gap_rect_point(rect, px)
        row = {}
        for cls, cmask in (("settled", m & ~moving), ("moving", m & moving)):
            if cmask.any():
                i = int(np.argmin(np.where(cmask, gap, np.inf)))
                row[cls] = (float(gap[i]), i + 1)
        out[pn] = row
    return out
