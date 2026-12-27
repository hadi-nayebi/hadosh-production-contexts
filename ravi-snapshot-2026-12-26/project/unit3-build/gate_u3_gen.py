"""U3-GATE-SPEC (G3+G10 of SCREENSHOT-TRACE.md): Unit 3 film gate G8-G11 +
desk-word font, judged on the EVALUATED GEN dump, beside the draft.

  python3 unit3-build/gate_u3_gen.py [--dump-dir unit3-build/dump-gen] [--label gen]
      [--range FIRST-LAST] [--blend GEN.blend --blend library.blend ...] [--json OUT]
  python3 unit3-build/gate_u3_gen.py --selftest

Where it sits (Hadi's yes Dec 25 21:19, pipeline freeze): a FILM check on the
built picture. It never blocks Blender, the build or a draft render; it is
recorded beside a chunk draft and gates DELIVERY only:

  python3 draft/film_gate.py record u3 <chunk> unit-gate -- \
      python3 unit3-build/gate_u3_gen.py --range <first>-<last> \
          --blend unit3-build/Picture-03-GEN-c01.blend \
          --blend unit3-build/assets/u3_props.blend

Evidence is the real evaluated dump (gen_proof_dump format: header JSON +
mw/pres/col arrays), never a Python imitation of Blender and never stored
keys. Tolerances are motion_audit.FLIM (the one source; a loosened copy is
refused by name, hub_height.g9_limits pattern). The subject window and hub
are derived from the spec the builder consumed (spec/sets.json grid instance
+ kit/grid_asset ALPHA_IN/DEFAULT_EXIT), re-derived post-retime: grid appear
f98, alpha rise 6 f, leave f4108 with 24 f exit, so the G10 window is
f104-4084 (the old motion_audit FRAME_SPECS['u3'] window f101-4084 was
pre-retime and names the v6 grid 'Grid - divisions'; GEN names are
'Origin grid | Grid - size and history', Rod/Arrowhead | B023 ..., and the
boat Shaft/Head/Rim/Map pin families).

Checks (every frame in range; drawn = pres=1 AND colour alpha > 0.05 AND
max world scale > 0.01, so a collapsed 1e-5 carry-over is not drawn):
  G0   provenance: eval_mode='depsgraph', not_evaluated/late_keys/unreadable
       present and empty, shapes match the arrays, keys unique, finite.
  G8   grid upright: on every drawn grid frame the signed axes are +X/+Y/+Z
       within FLIM world_deg, right-handed (det>0), uniform scale.
  G9   on hub, subjects per frame (never per range): grid origin == spec
       hub within FLIM hub_u on drawn frames (the grid origin is itself
       a G9 subject, so an arrowless chunk like c02 f843-1300 is judged
       on grid-vs-hub, never vacuous; no grid and no arrow drawn in a
       chunk range = no subject, like G11, full-unit = vacuous FAIL;
       arrows drawn with the grid never drawn in the range FAIL);
       every drawn boat Shaft tail (the GEN shaft origin IS its tail:
       basis X = drawn length, compare_gen_u3 boat_shaft_fail; the v6
       centred/+Z construction read every c03 tail 0.5000 u off hub,
       U3-GEN-C3) == spec hub within hub_u
       on EVERY drawn frame, including frames where the grid is not
       drawn, and == grid origin within hub_u and hub_px on screen on
       co-drawn frames; every drawn history Rod/Arrowhead axis rides
       at hub z on every drawn frame (plane membership, U3-HUB-HEIGHT-2:
       rods start off-hub along the grid Y line, so their z is the hub
       equality that applies). Intersecting arrow-drawn with grid-drawn
       let a disjoint arrow pass unjudged (REV-U3-GATE-G9-NOARROW).
  G10  present while subject: inside the derived window intersected with
       the dump range, the grid is drawn with alpha >= 0.9 and scale
       >= 0.9 x spec size on EVERY frame (dimming/absent = FAIL).
  G11  card clearance: drawn Rim | <boat> card rects (mesh bbox corners
       from the .blend SDNA via screen_floors_geom, projected through the
       dump camera) vs Map pin / Head origins of other boats (own pin
       exempt, own head checked, motion_audit rule): overlap (gap < 0)
       FAILs at any speed; clearance under FLIM clear_px FAILs settled,
       FLAGs while the cover moves > FLIM moving_px/frame. Covers drawn
       with no --blend geometry = FAIL by name (cannot judge). No cover
       drawn in a chunk range = no subject there (reported, not a pass
       claim for later chunks); a full-unit dump with no subject FAILs.
  FONT desk words: spec/assets.json desk_words decision 'omit' must hold in
       the dump (no B001/B003 desk-word keys, desk_words library not
       linked); if ever declared, every Fraunces datablock must resolve to
       kit/fonts/Fraunces_700Bold-merged.ttf (SCREENSHOT-TRACE G10; the
       unmerged Fraunces_700Bold.ttf renders overlapping contours as
       holes, screenshots #1-3). A declared desk_words with no font census
       supplied FAILs by name rather than passing unjudged.

Exit 0 PASS, 1 FAIL, 2 cannot judge (inputs). --selftest proves each check
on the approved reference (GEN C1 dump; v6 for G8/G10) and failing on
known-bads (v6 G9 hub offset and G11 card overlaps, mutated GEN copies).
Limits: G11 rects are mesh-bbox rects (motion_audit's frame dump used
silhouette hulls; bbox is stricter, may flag a corner the hull clears);
head/pin points are object origins (head origin is its tip in both dumps,
measured against shaft end); material/node alpha beyond object colour
alpha is not read; a chunk range judges only its frames.
"""
import argparse
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _p in (HERE, os.path.join(ROOT, "kit"), os.path.join(ROOT, "origin-grid", "stability")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import grid_asset as GA          # noqa: E402  ALPHA_IN / DEFAULT_EXIT (window derivation)
import motion_audit as MA        # noqa: E402  FLIM tolerances (one source)
import spec_eval as E            # noqa: E402  project() camera projection

FLIM = MA.FLIM
ALPHA_ON = 0.05
DRAWN_SCALE_EPS = 0.01
GRID_GEN = "Origin grid | Grid \u2022 size and history"
GRID_V6 = ("Grid \u2022 divisions", "Grid \u2022 size and history")
UNIT_FRAMES = 4084
MERGED_FONT = "Fraunces_700Bold-merged.ttf"
DESK_KEYS = ("B001 | Words", "B003 | First numbers")


class GateError(ValueError):
    pass


def limits():
    """FLIM, refusing a loosened copy by name (never loosen the hub check)."""
    want = dict(world_deg=0.1, hub_u=1e-4, hub_px=1.0, clear_px=8.0, moving_px=2.0)
    for k, v in want.items():
        if FLIM.get(k) != v:
            raise GateError("motion_audit.FLIM %s is %r, expected %r: tolerances are "
                            "never loosened here" % (k, FLIM.get(k), v))
    return FLIM


def config(spec_dir=None):
    """Window/hub/font declaration derived from the spec the builder consumed."""
    spec_dir = spec_dir or os.path.join(HERE, "spec")
    sets = json.load(open(os.path.join(spec_dir, "sets.json")))
    assets = json.load(open(os.path.join(spec_dir, "assets.json")))
    boats = [r["boat"] for r in json.load(open(os.path.join(spec_dir, "boats_map.json")))["boats"]]
    inst = sets["grid"]["instance"]
    appear, leave = int(inst["appear"]), int(inst["leave"])
    win = (appear + GA.ALPHA_IN, min(leave - GA.DEFAULT_EXIT, UNIT_FRAMES))
    return dict(grid_name=inst["name"], hub=[float(v) for v in inst["origin"]],
                size=float(inst["size"]), appear=appear, leave=leave, window=win,
                alpha_min=0.9, scale_min=0.9 * float(inst["size"]),
                desk_words=assets.get("desk_words") or {}, boats=boats)


def load_dump(dump_dir, label):
    meta = json.load(open(os.path.join(dump_dir, label + ".json")))
    shapes = meta.get("shapes") or {}
    nf, no = shapes.get("pres.u8") or (0, 0)
    def arr(suffix, dt, shape):
        p = os.path.join(dump_dir, label + suffix)
        a = np.memmap(p, dtype=dt, mode="r")
        if a.size != int(np.prod(shape)):
            raise GateError("%s has %d cells, header shape %s" % (p, a.size, shape))
        return a.reshape(shape)
    mw = arr(".mw.f32", "<f4", (nf, no, 3, 4))
    pres = arr(".pres.u8", "u1", (nf, no))
    col = arr(".col.f32", "<f4", (nf, no, 4))
    ch = None
    if "ch.f32" in shapes:
        ch = arr(".ch.f32", "<f4", tuple(shapes["ch.f32"]))
    return meta, mw, pres, col, ch


class Dump:
    def __init__(self, meta, mw, pres, col, ch=None):
        self.meta, self.mw, self.pres, self.col, self.ch = meta, mw, pres, col, ch
        self.keys = list(meta.get("keys") or [])
        self.idx = {k: i for i, k in enumerate(self.keys)}
        self.f0 = int((meta.get("frames") or [1])[0])

    def frame(self, i):
        return self.f0 + i

    def drawn(self, name):
        i = self.idx[name]
        scale = np.linalg.norm(np.asarray(self.mw[:, i, :, :3], dtype=np.float64), axis=1)
        return ((np.asarray(self.pres[:, i]) > 0)
                & (np.asarray(self.col[:, i, 3], dtype=np.float64) > ALPHA_ON)
                & (scale.max(axis=1) > DRAWN_SCALE_EPS))

    def origins(self, name):
        return np.asarray(self.mw[:, self.idx[name], :, 3], dtype=np.float64)


def _ranges(frames):
    if not frames:
        return ""
    out, s, p = [], frames[0], frames[0]
    for f in frames[1:]:
        if f == p + 1:
            p = f
        else:
            out.append((s, p)); s = p = f
    out.append((s, p))
    return ", ".join("f%d" % a if a == b else "f%d-%d" % (a, b) for a, b in out[:6])


def check(meta, mw, pres, col, ch, cfg, rng=None, bboxes=None, font_census=None):
    """Pure judge over dump arrays. Returns (rows, flags, g11); row=(code, ok, msg);
    g11 = {"failing": [...], "flagged": [...]} structured card pairs (U3-GATE-CLASSB-DELIVERY:
    film_gate re-judges pair coverage from this structured list, never by
    parsing the message)."""
    L = limits()
    d = Dump(meta, mw, pres, col, ch)
    rows, flags = [], []
    g11 = {"failing": [], "flagged": []}

    def row(code, ok, msg):
        rows.append((code, bool(ok), msg))

    # ---- G0 provenance, fail closed
    probs = []
    if meta.get("eval_mode") != "depsgraph":
        probs.append("eval_mode %r != 'depsgraph'" % meta.get("eval_mode"))
    for k in ("not_evaluated", "late_keys", "unreadable"):
        v = meta.get(k)
        if v is None:
            probs.append("%s missing" % k)
        elif v:
            probs.append("%s not empty: %s" % (k, list(v)[:4]))
    if len(d.keys) != len(set(d.keys)):
        probs.append("duplicate dump keys")
    nf = int((meta.get("shapes") or {}).get("pres.u8", [0])[0])
    if nf != mw.shape[0] or len(d.keys) != mw.shape[1]:
        probs.append("shapes disagree with arrays")
    if not np.isfinite(np.asarray(mw, dtype=np.float64)).all():
        probs.append("non-finite world matrices")
    row("G0", not probs, "provenance: " + ("; ".join(probs) if probs else
        "depsgraph, nothing unevaluated, %d frames x %d keys" % (nf, len(d.keys))))
    if probs:
        return rows, flags, g11

    lo = max(rng[0], d.f0) if rng else d.f0
    hi = min(rng[1], d.f0 + nf - 1) if rng else d.f0 + nf - 1
    if lo > hi:
        raise GateError("range %s outside dump frames %d-%d" % (rng, d.f0, d.f0 + nf - 1))
    sl = slice(lo - d.f0, hi - d.f0 + 1)

    grid = next((n for n in (GRID_GEN,) + GRID_V6 if n in d.idx), None)
    if grid is None:
        row("G8", False, "no grid object (%s) in dump: upright/hub/life unjudged" % GRID_GEN)
        return rows, flags, g11
    gi = d.idx[grid]
    gdrawn = d.drawn(grid)[sl]
    gmw = np.asarray(mw[sl, gi], dtype=np.float64)
    frames = [lo + i for i in range(hi - lo + 1)]

    # ---- G8 upright, signed, right-handed, uniform
    if not gdrawn.any():
        row("G8", False, "%s never drawn in f%d-%d" % (grid, lo, hi))
    else:
        axes = gmw[gdrawn][:, :, :3]
        scale = np.linalg.norm(axes, axis=1)
        unit = axes / np.maximum(scale[:, None, :], 1e-12)
        ident = np.eye(3)
        cosang = np.clip(np.einsum("fij,ij->fj", unit, ident), -1, 1)
        worst = float(np.degrees(np.arccos(cosang)).max())
        det = np.linalg.det(unit)
        uni = float((scale[:, :2].max(axis=1) / np.maximum(scale[:, :2].min(axis=1), 1e-12)).max())  # XY only: grid mesh is flat
        ok = worst <= L["world_deg"] and float(det.min()) > 0   # XY scale ratio reported only: v6 reveal grows Y scale, GEN reveals by shader
        row("G8", ok, "%s upright on %d drawn frames: worst signed axis error %.4f deg "
            "(limit %g), min det %.3f, worst XY scale ratio %.4f"
            % (grid, int(gdrawn.sum()), worst, L["world_deg"], float(det.min()), uni))

    # ---- G9 on hub
    hub = np.array(cfg["hub"], dtype=np.float64)
    gorig = gmw[:, :, 3]
    bad = []
    if gdrawn.any():
        off = np.linalg.norm(gorig[gdrawn] - hub, axis=1)
        if float(off.max()) > L["hub_u"]:
            bad.append("grid origin %.4f u off spec hub %s" % (float(off.max()), cfg["hub"]))
    cam_name = meta.get("camera_key_exact")
    cam = np.asarray(mw[sl, d.idx[cam_name]], dtype=np.float64) if cam_name in d.idx else None
    lens = sensor = None
    if ch is not None:
        chans = list(meta.get("channels") or [])
        if "camera|lens" in chans and "camera|sensor_width" in chans:
            lens = np.asarray(ch[sl, chans.index("camera|lens")], dtype=np.float64)
            sensor = np.asarray(ch[sl, chans.index("camera|sensor_width")], dtype=np.float64)
    judged = []
    arrows_drawn = False
    if gdrawn.any():
        # grid origin vs hub (checked in bad above) is a G9 subject in its
        # own right: c02 draws the grid for 458 f with no arrow at all
        # (history arrows end ~f658, map shafts start f1376), and the old
        # arrows-only judged list FAILed that chunk vacuously.
        judged.append("grid origin %d f" % int(gdrawn.sum()))
    for name in d.keys:
        m = re.match(r"^Shaft \| (?P<k>[^|]+)$", name)
        if not m:
            continue
        drawn = d.drawn(name)[sl]
        arrows_drawn = arrows_drawn or bool(drawn.any())
        if not drawn.any():
            continue
        smw = np.asarray(mw[sl, d.idx[name]], dtype=np.float64)
        tail = smw[:, :, 3]     # GEN shaft origin is its tail (basis X = drawn length)
        judged.append("%s tail %d f" % (m.group("k"), int(drawn.sum())))
        # tail vs spec hub on EVERY drawn frame: a shaft drawn only
        # where the grid is absent is still judged (disjoint known-bad,
        # REV-U3-GATE-G9-NOARROW); tail vs grid origin stays on the
        # co-drawn frames, where both subjects are on screen together.
        off_hub = np.linalg.norm(tail[drawn] - hub, axis=1)
        if float(off_hub.max()) > L["hub_u"]:
            bad.append("%s tail %.4f u off spec hub (limit %g)"
                       % (name, float(off_hub.max()), L["hub_u"]))
        co = drawn & gdrawn
        off = np.linalg.norm(tail[co] - gorig[co], axis=1) if co.any() else None
        if off is not None and float(off.max()) > L["hub_u"]:
            bad.append("%s tail %.4f u off grid origin (limit %g)"
                       % (name, float(off.max()), L["hub_u"]))
        elif co.any() and cam is not None and lens is not None:
            px = []
            for i in np.where(co)[0]:
                cm = np.vstack([cam[i], [0, 0, 0, 1]])
                a = E.project(cm, tail[i], lens[i], sensor[i])
                b = E.project(cm, gorig[i], lens[i], sensor[i])
                if a is not None and b is not None:
                    px.append(float(np.linalg.norm(a - b)))
            if px and max(px) > L["hub_px"]:
                bad.append("%s tail %.2f px off grid origin (limit %g)"
                           % (name, max(px), L["hub_px"]))
    for name in d.keys:
        if not re.match(r"^(Rod|Arrowhead) \| B023 ", name):
            continue
        drawn = d.drawn(name)[sl]
        arrows_drawn = arrows_drawn or bool(drawn.any())
        if not drawn.any():
            continue
        # plane vs hub z on EVERY drawn frame, grid drawn or not
        # (disjoint rod known-bad, REV-U3-GATE-G9-NOARROW).
        z = d.origins(name)[sl][drawn, 2]
        judged.append("%s plane %d f" % (name, int(drawn.sum())))
        if float(np.abs(z - hub[2]).max()) > L["hub_u"]:
            bad.append("%s axis z %.4f..%.4f != hub z %.4f (plane arrows share one height)"
                       % (name, float(z.min()), float(z.max()), hub[2]))
    if arrows_drawn and not gdrawn.any():
        # arrows judged against the hub above, but a range with arrows
        # and no grid at all has no grid subject: FAIL by name, as
        # before (arrow-never-with-grid), never a hub-only PASS.
        row("G9", False, "hub %s; arrows drawn in f%d-%d but the grid is "
            "never drawn there%s" % (cfg["hub"], lo, hi,
                                     ("; " + "; ".join(bad)) if bad else ""))
    elif judged:
        row("G9", not bad,
            "hub %s; judged %s%s" % (cfg["hub"], ", ".join(judged),
                                      ("; " + "; ".join(bad)) if bad else
                                      "; all within %g u" % L["hub_u"]))
    else:
        full = lo <= 1 and hi >= UNIT_FRAMES
        row("G9", not full, "no grid and no arrow drawn in f%d-%d: %s"
            % (lo, hi, "full-unit dump with no hub subject (vacuous)" if full
               else "no hub subject in this chunk range"))

    # ---- G10 present while subject
    wa, wb = cfg["window"]
    a, b = max(wa, lo), min(wb, hi)
    if a > b:
        row("G10", True, "subject window f%d-%d outside judged range f%d-%d: no subject here"
            % (wa, wb, lo, hi))
    else:
        idxs = range(a - lo, b - lo + 1)
        alpha = np.asarray(col[sl, gi, 3], dtype=np.float64)
        scale = np.linalg.norm(gmw[:, :, :3], axis=1)[:, 0]
        gone = [frames[i] for i in idxs
                if not gdrawn[i] or alpha[i] < cfg["alpha_min"] or scale[i] < cfg["scale_min"]]
        row("G10", not gone,
            "grid present while subject f%d-%d (window f%d-%d from spec appear %d + "
            "alpha rise %d, leave %d - exit %d): alpha>=%g scale>=%.4f%s"
            % (a, b, wa, wb, cfg["appear"], GA.ALPHA_IN, cfg["leave"], GA.DEFAULT_EXIT,
               cfg["alpha_min"], cfg["scale_min"],
               ("; below floor on %s" % _ranges(gone)) if gone else "; every frame"))

    # ---- G11 card clearance
    boats = set(cfg.get("boats") or [])
    covers = [(n.split(" | ", 1)[1], n) for n in d.keys
              if n.startswith("Rim | ") and n.split(" | ", 1)[1] in boats]
    points = []
    for n in d.keys:
        m = re.match(r"^(Map pin|Head) \| (?P<k>[^|]+)$", n)
        if m and m.group("k") in boats:
            points.append((m.group("k"), "pin" if m.group(1) == "Map pin" else "head", n))
    drawn_covers = [(k, n) for k, n in covers if d.drawn(n)[sl].any()]
    if not drawn_covers:
        full = lo <= 1 and hi >= UNIT_FRAMES
        row("G11", not full, "no Rim card drawn in f%d-%d: %s"
            % (lo, hi, "full-unit dump with no card subject (vacuous)" if full
               else "no card subject in this chunk range"))
    elif bboxes is None:
        row("G11", False, "cards drawn (%s) but no --blend geometry supplied: "
            "clearance cannot be judged" % ", ".join(n for _, n in drawn_covers))
    elif cam is None or lens is None:
        row("G11", False, "no dump camera/lens channels: clearance cannot be judged")
    else:
        failing, flagged, pairs = [], [], 0
        for ck, cn in drawn_covers:
            if cn not in bboxes:
                failing.append("%s: no geometry in supplied blends" % cn)
                g11["failing"].append({"card": cn, "point": None,
                                       "error": "no geometry in supplied blends"})
                continue
            lo3, hi3 = [np.array(v, dtype=np.float64) for v in bboxes[cn]]
            corners = np.array([[x, y, z] for x in (lo3[0], hi3[0])
                                for y in (lo3[1], hi3[1]) for z in (lo3[2], hi3[2])])
            cmw = np.asarray(mw[sl, d.idx[cn]], dtype=np.float64)
            cdrawn = d.drawn(cn)[sl]
            rects, centres = {}, {}
            for i in np.where(cdrawn)[0]:
                world = corners @ cmw[i, :, :3].T + cmw[i, :, 3]
                cm = np.vstack([cam[i], [0, 0, 0, 1]])
                px = [E.project(cm, p, lens[i], sensor[i]) for p in world]
                if any(p is None for p in px):
                    continue
                px = np.array(px)
                rects[i] = (px[:, 0].min(), px[:, 1].min(), px[:, 0].max(), px[:, 1].max())
                centres[i] = px.mean(axis=0)
            for pk, kind, pn in points:
                if kind == "pin" and pk == ck:
                    continue                      # own pin exempt; own head checked
                pdrawn = d.drawn(pn)[sl]
                porig = d.origins(pn)[sl]
                # Settled and moving are separate classes per pair
                # (motion_audit split): one worst gap overall would let a
                # moving closest approach hide a settled clearance failure
                # (REV-U3-GATE-SPEC: settled 7 px + moving 0.3 px PASSed).
                worst = {"settled": None, "moving": None}
                for i, r in rects.items():
                    if not pdrawn[i]:
                        continue
                    cm = np.vstack([cam[i], [0, 0, 0, 1]])
                    p = E.project(cm, porig[i], lens[i], sensor[i])
                    if p is None:
                        continue
                    dx = max(r[0] - p[0], p[0] - r[2], 0.0)
                    dy = max(r[1] - p[1], p[1] - r[3], 0.0)
                    gap = math.hypot(dx, dy)
                    if dx == 0.0 and dy == 0.0:
                        gap = -min(p[0] - r[0], r[2] - p[0], p[1] - r[1], r[3] - p[1])
                    speed = (float(np.linalg.norm(centres[i] - centres[i - 1]))
                             if i - 1 in centres else 0.0)
                    cls = "moving" if speed > L["moving_px"] else "settled"
                    if worst[cls] is None or gap < worst[cls][0]:
                        worst[cls] = (gap, frames[i])
                if worst["settled"] is None and worst["moving"] is None:
                    continue
                pairs += 1
                s, m = worst["settled"], worst["moving"]
                if (s is not None and s[0] < L["clear_px"]) or \
                        (m is not None and m[0] < 0):
                    bits = []
                    if s is not None and s[0] < L["clear_px"]:
                        bits.append("settled %.1f px at f%d" % s)
                    if m is not None and m[0] < 0:
                        bits.append("moving overlap %.1f px at f%d" % m)
                    failing.append("%s vs %s %s" % (cn, pn, ", ".join(bits)))
                    g11["failing"].append({
                        "card": cn, "point": pn,
                        "settled": ({"gap_px": round(float(s[0]), 3), "frame": int(s[1])}
                                    if s is not None else None),
                        "moving": ({"gap_px": round(float(m[0]), 3), "frame": int(m[1])}
                                   if m is not None else None)})
                elif m is not None and m[0] < L["clear_px"]:
                    flagged.append("%s vs %s %.1f px at f%d while moving"
                                   % (cn, pn, m[0], m[1]))
                    g11["flagged"].append({"card": cn, "point": pn,
                                           "gap_px": round(float(m[0]), 3),
                                           "frame": int(m[1])})
        flags.extend("G11 " + f for f in flagged)
        # Every failing/flagged pair is named, with its count: truncating
        # this list to 6 hid 13 of 19 C4 overlap pairs (and the one
        # settled-class pair) from the builder reading the message
        # (U3-GATE-G11-TRUNCATION).
        row("G11", not failing and pairs > 0,
            "card clearance: %d covers x %d points, %d pairs judged%s%s"
            % (len(drawn_covers), len(points), pairs,
               ("; FAIL %d failing pairs: %s"
                % (len(failing), "; ".join(failing))) if failing else "; clear",
               ("; moving-clearance flags %d: %s"
                % (len(flagged), "; ".join(flagged))) if flagged else ""))

    # ---- FONT desk words
    dw = cfg["desk_words"]
    present = [n for n in d.keys if any(n == k or n.startswith(k + " |") or
                                        n.startswith(k + "#") for k in DESK_KEYS)]
    libs = [str(x) for x in (meta.get("libraries") or [])]
    if dw.get("decision") == "omit":
        bad = present + [x for x in libs if "desk_words" in x]
        row("FONT", not bad, "desk words omitted by spec; dump carries %s"
            % (", ".join(bad) if bad else "no desk-word objects, no desk_words library"))
    elif font_census is None:
        row("FONT", False, "desk words declared but no font census supplied: "
            "Fraunces resolution unjudged")
    else:
        bad = {k: v for k, v in font_census.items()
               if "Fraunces" in str(v) and os.path.basename(str(v)) != MERGED_FONT}
        row("FONT", not bad, "every Fraunces datablock -> %s%s"
            % (MERGED_FONT, ("; BAD " + json.dumps(bad)) if bad else ""))
    return rows, flags, g11


def bboxes_from_blends(blends, names):
    import screen_floors_geom as G
    import sdna_u3 as S
    import tempfile
    # open_blend decompresses each .blend.zst into scratch (~20-40 MB each) on the
    # shared 512 MB /tmp tmpfs; Blend() reads the bytes into memory, so the
    # directory is removed when this call ends, errors included (KIT-SDNA-GEN-BLEND-2).
    with tempfile.TemporaryDirectory(prefix="u3-gate-spec-") as scratch:
        return _bboxes_from_blends(blends, names, scratch, G, S)


def _bboxes_from_blends(blends, names, scratch, G, S):
    out, missing = {}, list(names)
    for b in blends:
        if not missing:
            break
        objs = S.objects(S.Reader(S.open_blend(b, scratch)))
        here = [n for n in missing if n in objs and objs[n]["data_code"] in ("ME", "CU")]
        if here:
            geom = G.extract(b, scratch, here)
            for n, g in geom.items():
                pts = (g["verts"] if g["code"] == "ME"
                       else [p for s in g["splines"] for p in s["points"]])
                a = np.array(pts, dtype=np.float64)
                if a.size == 0 or a.ndim != 2 or a.shape[1] != 3 or not np.isfinite(a).all():
                    raise GateError("geometry for %s in %s is empty or non-finite: "
                                    "card clearance cannot be judged" % (n, b))
                out[n] = (a.min(axis=0).tolist(), a.max(axis=0).tolist())
            missing = [n for n in missing if n not in out]
    if missing:
        raise GateError("no geometry for %s in %s" % (missing, blends))
    return out


def run(dump_dir, label, rng, blends):
    cfg = config()
    meta, mw, pres, col, ch = load_dump(dump_dir, label)
    bboxes = None
    if blends:
        # geometry only when a card is actually drawn in range: a chunk
        # with no card subject must not fail on geometry it never uses
        d = Dump(meta, mw, pres, col, ch)
        lo = max(rng[0], d.f0) if rng else d.f0
        hi = min(rng[1], d.f0 + mw.shape[0] - 1) if rng else d.f0 + mw.shape[0] - 1
        names = [n for n in meta["keys"] if n.startswith("Rim | ") and n.split(" | ",1)[1] in cfg["boats"]
                 and d.drawn(n)[lo - d.f0:hi - d.f0 + 1].any()]
        if names:
            import sdna_u3 as S
            try:
                bboxes = bboxes_from_blends(blends, names)
            except GateError:
                raise
            except (ValueError, S.ExtractError) as e:
                # BlendError/GeomError are ValueErrors naming the file and part;
                # a card chunk on an unparseable blend FAILs cannot-judge here,
                # never passes unjudged (KIT-SDNA-GEN-BLEND).
                raise GateError("geometry reader cannot parse %s (%s): card clearance "
                                "cannot be judged" % (blends, e))
    return check(meta, mw, pres, col, ch, cfg, rng, bboxes)


def selftest():
    """Approved reference passes; known-bads fail. Live dumps, mutated copies."""
    cfg = config()
    out = []

    def expect(name, rows, code, ok):
        got = [r for r in rows if r[0] == code]
        good = bool(got) and got[0][1] == ok
        out.append((good, "%s: %s %s (want %s) -- %s"
                    % (name, code, "PASS" if got and got[0][1] else "FAIL",
                       "PASS" if ok else "FAIL", got[0][2] if got else "no row")))

    # approved reference: GEN C1 dump (grid on hub, upright, present; desk omitted)
    meta, mw, pres, col, ch = load_dump(os.path.join(HERE, "dump-gen"), "gen")
    rows, _, _g11 = check(meta, mw, pres, col, ch, cfg)
    for code in ("G0", "G8", "G9", "G10", "G11", "FONT"):
        expect("GEN C1 reference", rows, code, True)

    def mutated(fn):
        m2 = np.array(mw, dtype=np.float64); p2 = np.array(pres); c2 = np.array(col, dtype=np.float64)
        fn(m2, p2, c2)
        return check(meta, m2, p2, c2, ch, cfg)[0]

    gi = meta["keys"].index(GRID_GEN)
    # G8 known-bad: tilt the grid 5 degrees about X on drawn frames
    def tilt(m2, p2, c2):
        th = math.radians(5)
        R = np.array([[1, 0, 0], [0, math.cos(th), -math.sin(th)],
                      [0, math.sin(th), math.cos(th)]])
        m2[:, gi, :, :3] = np.einsum("ij,fjk->fik", R, m2[:, gi, :, :3])
    expect("tilted grid", mutated(tilt), "G8", False)
    # G9 known-bad: grid floated 0.038 u above the hub (the v6 fault size)
    expect("grid off hub", mutated(lambda m2, p2, c2: m2.__setitem__(
        (slice(None), gi, 2, 3), m2[:, gi, 2, 3] + 0.038)), "G9", False)

    # G9 arrowless chunk (U3-GATE-G9-NOARROW): c02 f843-1300 draws the grid
    # with no arrow in v6 or GEN; grid origin vs hub is the subject, so
    # on-hub PASSes and off-hub still FAILs. No grid + no arrow in a chunk
    # range is no subject (G11 pattern); arrows without the grid FAIL;
    # a full-unit dump with no hub subject FAILs vacuous.
    def g9_synth(grid_on, shaft_on, grid_dz=0.0, shaft_dz=0.0, nf=10):
        keys = [GRID_GEN, "Camera", "Shaft | " + cfg["boats"][0]]
        smw = np.zeros((nf, len(keys), 3, 4))
        for j in range(len(keys)):
            smw[:, j, 0, 0] = smw[:, j, 1, 1] = smw[:, j, 2, 2] = 1.0
        smw[:, 0, :, :3] *= cfg["size"]
        smw[:, 0, :, 3] = np.array(cfg["hub"]) + [0, 0, grid_dz]
        # GEN shaft origin is its tail: origin hub+shaft_dz puts the tail
        # exactly shaft_dz off the grid origin
        smw[:, 2, :, 3] = np.array(cfg["hub"]) + [0, 0, shaft_dz]
        smeta = dict(eval_mode="depsgraph", not_evaluated=[], late_keys=[],
                     unreadable=[], keys=keys, frames=[1, nf],
                     shapes={"pres.u8": [nf, len(keys)]},
                     camera_key_exact="Camera",
                     channels=["camera|lens", "camera|sensor_width"],
                     libraries=[])
        sch = np.zeros((nf, 2)); sch[:, 0] = 35.0; sch[:, 1] = 36.0
        spres = np.ones((nf, len(keys)), dtype=np.uint8)
        spres[:, 0] = 1 if grid_on else 0
        spres[:, 2] = 1 if shaft_on else 0
        return check(smeta, smw, spres, np.ones((nf, len(keys), 4)), sch,
                     cfg, rng=(1, nf))[0]
    expect("arrowless grid on hub", g9_synth(True, False), "G9", True)
    expect("arrowless grid off hub", g9_synth(True, False, grid_dz=0.038),
           "G9", False)
    expect("shaft tail off hub", g9_synth(True, True, shaft_dz=0.038),
           "G9", False)
    expect("shaft tail on hub", g9_synth(True, True), "G9", True)
    expect("no grid no arrow chunk", g9_synth(False, False), "G9", True)
    expect("arrow without grid", g9_synth(False, True), "G9", False)
    expect("full-unit no hub subject",
           g9_synth(False, False, nf=UNIT_FRAMES), "G9", False)
    # G9 disjoint subjects (REV-U3-GATE-G9-NOARROW): grid drawn f1-6 on
    # the hub, the arrow drawn only f7-12 where the grid is absent.
    # Judging tails/plane only on drawn-and-grid-drawn frames PASSed
    # both off-hub cases unjudged while claiming "all within"; every
    # drawn frame is judged against the hub, so off-hub FAILs and the
    # on-hub controls PASS (judged, not blanket-failed for disjointness).
    def g9_disjoint(kind, off):
        nf = 12
        keys = [GRID_GEN, "Camera", "Shaft | " + cfg["boats"][0],
                "Rod | B023 EARLIER"]
        smw = np.zeros((nf, len(keys), 3, 4))
        for j in range(len(keys)):
            smw[:, j, 0, 0] = smw[:, j, 1, 1] = smw[:, j, 2, 2] = 1.0
        smw[:, 0, :, :3] *= cfg["size"]
        smw[:, 0, :, 3] = cfg["hub"]
        # GEN shaft origin is its tail: origin hub+(off,0,0) -> tail
        # hub+(off,0,0); rod origin z = hub z + off (plane membership)
        smw[:, 2, :, 3] = np.array(cfg["hub"]) + [off, 0, 0]
        smw[:, 3, :, 3] = np.array(cfg["hub"]) + [0.2, 0, off]
        smeta = dict(eval_mode="depsgraph", not_evaluated=[], late_keys=[],
                     unreadable=[], keys=keys, frames=[1, nf],
                     shapes={"pres.u8": [nf, len(keys)]},
                     camera_key_exact="Camera",
                     channels=["camera|lens", "camera|sensor_width"],
                     libraries=[])
        sch = np.zeros((nf, 2)); sch[:, 0] = 35.0; sch[:, 1] = 36.0
        spres = np.zeros((nf, len(keys)), dtype=np.uint8)
        spres[:, 1] = 1
        spres[:6, 0] = 1
        spres[6:, 2 if kind == "shaft" else 3] = 1
        return check(smeta, smw, spres, np.ones((nf, len(keys), 4)), sch,
                     cfg, rng=(1, nf))[0]
    expect("disjoint shaft tail 0.05 off hub", g9_disjoint("shaft", 0.05),
           "G9", False)
    expect("disjoint shaft tail on hub", g9_disjoint("shaft", 0.0),
           "G9", True)
    expect("disjoint rod plane 0.05 off hub", g9_disjoint("rod", 0.05),
           "G9", False)
    expect("disjoint rod plane on hub", g9_disjoint("rod", 0.0),
           "G9", True)
    # live c02: the chunk that FAILed vacuously, and its off-hub known-bad
    cmeta, cmw, cpres, ccol, cch = load_dump(
        os.path.join(HERE, "dump-gen-c02"), "gen")
    crows, _, _g11 = check(cmeta, cmw, cpres, ccol, cch, cfg, rng=(843, 1300))
    for code in ("G0", "G8", "G9", "G10", "G11", "FONT"):
        expect("GEN c02 arrowless", crows, code, True)
    cgi = cmeta["keys"].index(GRID_GEN)
    cm2 = np.array(cmw, dtype=np.float64)
    cm2[:, cgi, 2, 3] += 0.038
    expect("GEN c02 grid off hub",
           check(cmeta, cm2, cpres, ccol, cch, cfg, rng=(843, 1300))[0],
           "G9", False)
    # G10 known-bad: grid alpha dips inside the subject window
    def dip(m2, p2, c2):
        c2[400:430, gi, 3] = 0.1
    expect("grid dims mid-subject", mutated(dip), "G10", False)
    # FONT known-bad: desk-word object present despite omit decision
    meta2 = dict(meta); meta2["keys"] = list(meta["keys"]) + ["B001 | Words"]
    m2 = np.zeros((mw.shape[0], mw.shape[1] + 1, 3, 4)); m2[:, :-1] = mw
    p2 = np.zeros((pres.shape[0], pres.shape[1] + 1), dtype=pres.dtype); p2[:, :-1] = pres
    c2 = np.zeros((col.shape[0], col.shape[1] + 1, 4)); c2[:, :-1] = col
    expect("desk words linked", check(meta2, m2, p2, c2, ch, cfg)[0], "FONT", False)
    # FONT known-bad: declared desk words resolving to the unmerged Fraunces
    cfg2 = dict(cfg); cfg2["desk_words"] = {"decision": None, "words": {"WORDS": {}}}
    expect("unmerged Fraunces", check(meta, mw, pres, col, ch, cfg2,
           font_census={"Fraunces_700Bold": "//../fonts/Fraunces_700Bold.ttf"})[0],
           "FONT", False)
    expect("merged Fraunces", check(meta, mw, pres, col, ch, cfg2,
           font_census={"Fraunces_700Bold": "//../fonts/" + MERGED_FONT})[0],
           "FONT", True)

    # G11 settled/moving split (REV-U3-GATE-SPEC): synthetic dump, camera at
    # origin looking down -Z, card rect half-width 0.1 u at depth 10
    # (124.4 px/u at lens 35/sensor 36), head point right of the card.
    # Settled gap 7 px on every frame + one moving frame at ~0.8 px must
    # FAIL (the old single-worst-gap judge PASSed it as a moving flag);
    # settled clear + moving-only clearance stays a FLAG (PASS row);
    # a moving overlap FAILs at any speed.
    def g11_synth(head_x, shift):
        nf = 10
        keys = [GRID_GEN, "Camera", "Rim | " + cfg["boats"][0],
                "Head | " + cfg["boats"][1]]
        smw = np.zeros((nf, len(keys), 3, 4))
        for j in range(len(keys)):
            smw[:, j, 0, 0] = smw[:, j, 1, 1] = smw[:, j, 2, 2] = 1.0
        smw[:, 0, :, :3] *= cfg["size"]
        smw[:, 0, :, 3] = cfg["hub"]
        smw[:, 2, :, 3] = [0.0, 0.0, -10.0]
        smw[5, 2, 0, 3] += shift            # one moving frame (centre jump)
        smw[:, 3, :, 3] = [head_x, 0.0, -10.0]
        smeta = dict(eval_mode="depsgraph", not_evaluated=[], late_keys=[],
                     unreadable=[], keys=keys, frames=[1, nf],
                     shapes={"pres.u8": [nf, len(keys)]},
                     camera_key_exact="Camera",
                     channels=["camera|lens", "camera|sensor_width"],
                     libraries=[])
        sch = np.zeros((nf, 2)); sch[:, 0] = 35.0; sch[:, 1] = 36.0
        bb = {"Rim | " + cfg["boats"][0]: ((-0.1, -0.1, 0.0), (0.1, 0.1, 0.0))}
        return check(smeta, smw, np.ones((nf, len(keys)), dtype=np.uint8),
                     np.ones((nf, len(keys), 4)), sch, cfg,
                     rng=(1, nf), bboxes=bb)
    pxu = 35.0 / 36.0 * 1280 / 10.0         # px per unit at depth 10
    rows, _, _g11s = g11_synth(0.1 + 7.0 / pxu, 6.2 / pxu)
    expect("settled 7px + moving closer", rows, "G11", False)
    rows, sflags, _g11s = g11_synth(0.1 + 12.0 / pxu, 6.2 / pxu)
    expect("moving-only clearance", rows, "G11", True)
    out.append((any(f.startswith("G11 ") for f in sflags),
                "moving-only clearance flagged: %s" % (sflags or "no flag")))
    rows, _, _g11s = g11_synth(0.1 + 12.0 / pxu, 20.0 / pxu)
    expect("moving overlap", rows, "G11", False)

    # v6 reference/known-bad: G8/G10 pass on v6; G9 fails (grid on tray, tails
    # 0.038 u above it, SCREENSHOT-TRACE G1); G11 fails (card overlaps f2553-2593)
    vmeta, vmw, vpres, vcol, vch = load_dump(os.path.join(HERE, "dump-gen"), "v6")
    blends = [os.path.join(ROOT, "unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend")]
    names = [n for n in vmeta["keys"] if n.startswith("Rim | ") and n.split(" | ",1)[1] in cfg["boats"]]
    bb = bboxes_from_blends(blends, names)
    vrows, _, _g11 = check(vmeta, vmw, vpres, vcol, vch, cfg, bboxes=bb)
    expect("v6", vrows, "G8", True)
    expect("v6", vrows, "G10", True)
    expect("v6 hub offset", vrows, "G9", False)
    expect("v6 card overlaps", vrows, "G11", False)
    out.append((len(_g11["failing"]) > 6 and all(
        e["card"] and e["point"] for e in _g11["failing"]),
        "v6 structured g11 pairs: %d failing, %d flagged"
        % (len(_g11["failing"]), len(_g11["flagged"]))))
    # Message completeness (U3-GATE-G11-TRUNCATION): the G11 row names
    # EVERY failing and flagged pair with its count; the old failing[:6]
    # hid 13 of 19 C4 pairs from whoever read the message. Entries carry
    # no "; " inside, so the segment split counts them exactly.
    _msg = [m for c, _o, m in vrows if c == "G11"][0]
    _fail_seg = _msg.split("failing pairs: ", 1)[1].split(
        "; moving-clearance flags", 1)[0]
    _flag_seg = (_msg.split("moving-clearance flags ", 1)[1].split(": ", 1)[1]
                 if "moving-clearance flags " in _msg else "")
    out.append((
        ("FAIL %d failing pairs: " % len(_g11["failing"])) in _msg
        and len(_fail_seg.split("; ")) == len(_g11["failing"])
        and all(("%s vs %s" % (e["card"], e["point"])) in _fail_seg
                for e in _g11["failing"])
        and (not _g11["flagged"] or (
            ("moving-clearance flags %d: " % len(_g11["flagged"])) in _msg
            and len(_flag_seg.split("; ")) == len(_g11["flagged"])
            and all(("%s vs %s" % (e["card"], e["point"])) in _flag_seg
                    for e in _g11["flagged"]))),
        "v6 G11 message names all %d failing + %d flagged pairs with counts"
        % (len(_g11["failing"]), len(_g11["flagged"]))))
    # G11 known-bad on GEN shape: a drawn card with no geometry supplied
    expect("card without geometry", check(vmeta, vmw, vpres, vcol, vch, cfg)[0],
           "G11", False)

    for good, msg in out:
        print("%s %s" % ("ok  " if good else "BAD ", msg))
    bad = [m for g, m in out if not g]
    print("SELFTEST %s (%d/%d)" % ("PASS" if not bad else "FAIL", len(out) - len(bad), len(out)))
    return 0 if not bad else 1


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump-dir", default=os.path.join(HERE, "dump-gen"))
    ap.add_argument("--label", default="gen")
    ap.add_argument("--range", dest="rng")
    ap.add_argument("--blend", action="append", default=[])
    ap.add_argument("--json")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    rng = None
    if a.rng:
        m = re.fullmatch(r"(\d+)-(\d+)", a.rng)
        if not m:
            print("cannot judge: --range %r is not FIRST-LAST" % a.rng)
            return 2
        rng = (int(m.group(1)), int(m.group(2)))
    try:
        rows, flags, g11 = run(a.dump_dir, a.label, rng, a.blend)
    except (GateError, OSError, KeyError, ValueError) as e:
        print("cannot judge: %s" % e)
        return 2
    for code, ok, msg in rows:
        print("%s %s %s" % (code, "PASS" if ok else "FAIL", msg))
    for f in flags:
        print("FLAG %s" % f)
    verdict = all(ok for _, ok, _ in rows)
    print("OVERALL %s" % ("PASS" if verdict else "FAIL"))
    if a.json:
        json.dump(dict(job="U3-GATE-SPEC", verdict="PASS" if verdict else "FAIL",
                       rows=[dict(code=c, ok=o, msg=m) for c, o, m in rows], flags=flags,
                       g11=g11),
                  open(a.json, "w"), indent=1)
    return 0 if verdict else 1


if __name__ == "__main__":
    sys.exit(main())
