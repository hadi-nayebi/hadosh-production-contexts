"""U4-COMPARE-GATE-AUDIO: Unit 4 film gate G0 + G8-G11 + ZAX + desk-word FONT, judged on the
EVALUATED GEN dump, beside the draft. Ported from unit3-build/gate_u3_gen.py (Unit 3 as built);
same checks, same FLIM tolerances, same fail-closed rules. Unit 4 changes:
  * unit length 1962 frames; spec dir unit4-build/spec (--spec overrides); hub/grid/size/appear/
    leave/z_axis come from spec/sets.json grid instance, refused by name while a TODO or wrong type.
  * G9 plane arrows are the spec's arrows.json history_axis ids ('Rod | <id>', 'Arrowhead | <id>'),
    not Unit 3's 'B023 ' prefix.
  * ZAX (new for Unit 4, story order -- Hadi Dec 26 01:02): the Z axis is first introduced in
    Unit 4 B036 ("We need a third number, pointing straight up from the tray"), drawn from f58 in
    the reference. Two Z sets, judged separately (U4-GATE-ZAX-FIX, review rev-u4-compare-gate-audio
    MUST-FIX 1: one pattern for both made the correct film FAIL with z_axis false):
      - KIT Z = the grid asset's own Z axis (kit/grid_asset.py: 'GridZ | spindle' mesh,
        'Origin grid | <name> | z spindle' instancer, '<name> | z+/z- ruler'), any type.
        Governed by spec grid z_axis: while z_axis is false, any drawn kit Z frame FAILs by name.
      - STORY Z = scene objects matching Z_PAT that are not kit Z ('Spindle | inlay', a
        'B036 | Speed axis' rod/arrowhead), MESH/CURVE/FONT. Judged whatever z_axis says: drawn
        before the intro frame FAILs by name; a range covering intro..intro+INTRO_GRACE with no
        Z (story, or kit when z_axis true) drawn FAILs (the narration introduces it, the picture
        must show it). With z_axis true the kit Z also must not draw before the intro.
    Intro frame = spec grid instance z_axis_from when declared, else the first drawn frame of the
    reference Z object ('Spindle | inlay') in unit4-build/dump/v3.
  * G0 treats a presence value other than 0/1 (the dumper writes 255 where it could not read a
    key, v3 f1865+) as unreadable, FAIL by name.

--- Unit 3 notes (unchanged; read u3/v6/4084 as u4/v3/1962) ---
U3-GATE-SPEC (G3+G10 of SCREENSHOT-TRACE.md): Unit 3 film gate G8-G11 +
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
UNIT_FRAMES = 1962
Z_PAT = re.compile(r"(?i)spindle|speed axis")
# kit grid Z axis names (kit/grid_asset.py MESH_SPINDLE / z spindle instancer / z+ z- rulers)
KIT_Z_PAT = re.compile(r"^GridZ\b|^Origin grid \|.*\| z spindle$|\| z[+-] ruler$")   # z+/z- end empties never render
Z_REF = "Spindle | inlay"   # reference Z object (v3 dump), first drawn f58
INTRO_GRACE = 30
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


SPEC_DIR = os.path.join(HERE, "spec")
REF_DUMP = (os.path.join(HERE, "dump"), "v3")


def _num(v, what, kind=float):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)):
        raise GateError("spec %s is %r: not a finite number (TODO not filled?)" % (what, v))
    if kind is int and float(v) != int(v):
        raise GateError("spec %s is %r: not an integer frame" % (what, v))
    return kind(v)


def ref_z_intro(ref=REF_DUMP):
    """First drawn frame of the reference Z object in the accepted v3 dump."""
    meta, mw, pres, col, ch = load_dump(*ref)
    d = Dump(meta, mw, pres, col, ch)
    if Z_REF not in d.idx:
        raise GateError("reference dump has no %r: Z intro frame cannot be derived" % Z_REF)
    dr = np.nonzero(d.drawn(Z_REF))[0]
    if not dr.size:
        raise GateError("reference %r never drawn: Z intro frame cannot be derived" % Z_REF)
    return d.frame(int(dr[0]))


def config(spec_dir=None):
    """Window/hub/font/z declaration derived from the spec the builder consumed; any unusable
    spec field (TODO placeholder, wrong shape) refuses by name as GateError, never a traceback."""
    spec_dir = spec_dir or SPEC_DIR
    try:
        return _config(spec_dir)
    except GateError:
        raise
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        raise GateError("spec %s not usable (TODO not filled or wrong shape): %s: %s"
                        % (spec_dir, type(e).__name__, e))


def _config(spec_dir):
    sets = json.load(open(os.path.join(spec_dir, "sets.json")))
    assets = json.load(open(os.path.join(spec_dir, "assets.json")))
    arrows = json.load(open(os.path.join(spec_dir, "arrows.json")))
    boats = [r["boat"] for r in json.load(open(os.path.join(spec_dir, "boats_map.json")))["boats"]]
    inst = sets["grid"]["instance"]
    origin = inst["origin"]
    if not (isinstance(origin, list) and len(origin) == 3):
        raise GateError("spec grid origin is %r: not [x, y, z] (TODO not filled?)" % (origin,))
    hub = [_num(v, "grid origin") for v in origin]
    appear, leave = _num(inst["appear"], "grid appear", int), _num(inst["leave"], "grid leave", int)
    size = _num(inst["size"], "grid size")
    if not isinstance(inst.get("z_axis"), bool):
        raise GateError("spec grid z_axis is %r: not a bool (story order undeclared)" % inst.get("z_axis"))
    z_from = inst.get("z_axis_from")
    z_from = _num(z_from, "grid z_axis_from", int) if z_from is not None else ref_z_intro()
    win = (appear + GA.ALPHA_IN, min(leave - GA.DEFAULT_EXIT, UNIT_FRAMES))
    hist_ids = [x["id"] for x in arrows.get("history_axis") or []]
    return dict(grid_name=inst["name"], hub=hub, size=size, appear=appear, leave=leave, window=win,
                alpha_min=0.9, scale_min=0.9 * size, desk_words=assets.get("desk_words") or {},
                boats=boats, z_axis=inst["z_axis"], z_from=z_from, hist_ids=hist_ids)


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
    _pv = np.unique(np.asarray(pres))
    if not set(int(v) for v in _pv) <= {0, 1}:
        _bad = np.argwhere(~np.isin(np.asarray(pres), (0, 1)))
        probs.append("presence values %s outside 0/1 (unreadable) first at f%d %s"
                     % (sorted(int(v) for v in _pv if v not in (0, 1)),
                        d.frame(int(_bad[0][0])), d.keys[int(_bad[0][1])]))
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
        m = re.match(r"^(Rod|Arrowhead) \| (?P<k>.+)$", name)
        if not m or m.group("k") not in set(cfg.get("hist_ids") or []):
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

    # ---- ZAX story order for the Z axis (Unit 4 introduces it at B036); kit Z and story Z
    # judged separately (U4-GATE-ZAX-FIX)
    types = meta.get("types") or {}
    kit_keys = [n for n in d.keys if KIT_Z_PAT.search(n)]
    story_keys = [n for n in d.keys if Z_PAT.search(n) and not KIT_Z_PAT.search(n)
                  and types.get(n, "MESH") in ("MESH", "CURVE", "FONT")]
    zdrawn = {n: d.drawn(n)[sl] for n in kit_keys + story_keys}

    def _fr(keys):
        return sorted({frames[i] for n in keys for i in np.nonzero(zdrawn[n])[0]})

    def _who(keys, fs):
        fs = set(fs)
        return ", ".join(n for n in keys if any(frames[i] in fs for i in np.nonzero(zdrawn[n])[0]))
    kit_fr, story_fr = _fr(kit_keys), _fr(story_keys)
    zf = int(cfg["z_from"])
    bits = []
    if not cfg["z_axis"] and kit_fr:
        bits.append("kit grid Z drawn while spec z_axis false on %s (%s)"
                    % (_ranges(kit_fr), _who(kit_keys, kit_fr)))
    shown = story_fr + (kit_fr if cfg["z_axis"] else [])
    early_s = [f for f in story_fr if f < zf]
    if early_s:
        bits.append("story Z drawn before the intro f%d on %s (%s)"
                    % (zf, _ranges(early_s), _who(story_keys, early_s)))
    early_k = [f for f in kit_fr if f < zf] if cfg["z_axis"] else []
    if early_k:
        bits.append("kit grid Z drawn before the intro f%d on %s (%s)"
                    % (zf, _ranges(early_k), _who(kit_keys, early_k)))
    need = lo <= zf and hi >= zf + INTRO_GRACE
    if need and not any(zf <= f <= zf + INTRO_GRACE for f in shown):
        bits.append("not drawn in f%d-%d although B036 introduces it" % (zf, zf + INTRO_GRACE))
    row("ZAX", not bits, "z_axis %s, intro f%d; kit Z %s; story Z %s; %s"
        % (str(cfg["z_axis"]).lower(), zf, ", ".join(kit_keys) or "none in dump",
           ", ".join(story_keys) or "none in dump",
           "; ".join(bits) if bits else (
               "first drawn f%d" % min(shown) if shown
               else "none drawn in f%d-%d (intro outside range)" % (lo, hi))))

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
    with tempfile.TemporaryDirectory(prefix="u4-gate-") as scratch:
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


def run(dump_dir, label, rng, blends, spec_dir=None):
    cfg = config(spec_dir)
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
    """Approved shapes pass; known-bads fail. Unit 4 has no GEN dump yet, so (U4 port):
    * real data = the accepted v3 reference dump sliced to C1 (f1-680) with a GEN-shaped grid
      instance injected at the reviewed hub (spec-hub-fill.json, U4-RIG-FILLS) -- G8/G10/ZAX/FONT
      judged on real v3 objects, header provenance fields set as a GEN dump carries them;
    * every Unit 3 synthetic G9/G11 probe, re-run with the Unit 4 fixture config;
    * ZAX probes on real v3 (Spindle | inlay drawn from its own intro) and planted early Z;
    * G0 on the untouched full v3 header (45 not_evaluated, 10 unreadable, presence 255 f1865+).
    The live spec is judged separately by config() once its TODOs are filled (refusal probed)."""
    hubfill = json.load(open(os.path.join(HERE, "spec-hub-fill.json")))["hub"]["point"]
    cfg = dict(grid_name="Grid \u2022 size and history", hub=[float(v) for v in hubfill],
               size=0.943098539, appear=40, leave=1962 + GA.DEFAULT_EXIT,
               window=(40 + GA.ALPHA_IN, 1962), alpha_min=0.9, scale_min=0.9 * 0.943098539,
               desk_words={"decision": "omit"},
               boats=["galleon", "yacht", "speedboat", "houseboat", "cutter"],
               z_axis=False, z_from=ref_z_intro(), hist_ids=["B023 EARLIER", "B023 RECENT"])
    # z_axis False = the live, approved spec (sets.json grid z_axis false: the scene draws Z)
    out = []

    def expect(name, rows, code, ok):
        got = [r for r in rows if r[0] == code]
        good = bool(got) and got[0][1] == ok
        out.append((good, "%s: %s %s (want %s) -- %s"
                    % (name, code, "PASS" if got and got[0][1] else "FAIL",
                       "PASS" if ok else "FAIL", got[0][2] if got else "no row")))

    out.append((cfg["z_from"] == 58, "Z intro derived from reference %r first drawn frame: f%d"
                % (Z_REF, cfg["z_from"])))
    live_z = json.load(open(os.path.join(SPEC_DIR, "sets.json")))["grid"]["instance"].get("z_axis")
    out.append((live_z is cfg["z_axis"], "live spec sets.json grid z_axis %r = fixture z_axis %r "
                "(ZAX probes below judge the live declaration)" % (live_z, cfg["z_axis"])))
    # live spec while TODO: config refuses by name, never judges with a placeholder
    try:
        live = config()
        out.append((live["z_axis"] == cfg["z_axis"], "live spec config() loads (filled): %s; z_axis %s "
                    "(fixture %s)" % (SPEC_DIR, live["z_axis"], cfg["z_axis"])))
    except GateError as e:
        out.append(("TODO" in str(e) or "not" in str(e), "live spec refused by name: %s" % e))

    # ---- real data: v3 C1 slice + injected GEN grid
    vmeta, vmw, vpres, vcol, vch = load_dump(*REF_DUMP)
    full_rows = check(vmeta, vmw, vpres, vcol, vch, cfg)[0]
    expect("full v3 header (not_evaluated/unreadable/presence 255)", full_rows, "G0", False)
    lo, hi = 1, 680
    KIT_SP, KIT_INST = "GridZ | spindle", "Origin grid | " + cfg["grid_name"] + " | z spindle"
    keys = list(vmeta["keys"]) + [KIT_SP, KIT_INST, GRID_GEN]   # kit Z keys present, never drawn
    nf, no, nv = hi - lo + 1, len(keys), len(vmeta["keys"])
    mw = np.zeros((nf, no, 3, 4)); mw[:, :nv] = vmw[lo - 1:hi]
    pres = np.zeros((nf, no), dtype=np.uint8); pres[:, :nv] = vpres[lo - 1:hi]
    col = np.ones((nf, no, 4)); col[:, :nv] = vcol[lo - 1:hi]
    ch = np.asarray(vch[lo - 1:hi], dtype=np.float64)
    gi = no - 1
    mw[:, gi, :, :3] = np.eye(3) * cfg["size"]; mw[:, gi, :, 3] = cfg["hub"]
    pres[cfg["appear"] - 1:, gi] = 1
    col[:, gi, 3] = 0.0
    col[cfg["appear"] - 1:, gi, 3] = np.clip(np.arange(nf - cfg["appear"] + 1) / GA.ALPHA_IN, 0, 1)
    # v3 carries the Unit 1/3 desk-word keys (B001 | Words..., B003 | First numbers..., never drawn
    # in v3); a GEN build under an 'omit' decision builds none, so the PASS control strips them
    # and the untouched v3 key list is the FONT known-bad below.
    raw_keys = list(keys)
    keys = ["desk-stripped %d" % i if any(n == k or n.startswith(k + " |") or n.startswith(k + "#")
                                          for k in DESK_KEYS) else n for i, n in enumerate(keys)]
    types = {k: (vmeta["types"].get(r, "MESH")) for k, r in zip(keys, raw_keys)}
    types[KIT_INST] = "EMPTY"   # collection instancer (kit/grid_asset.py), draws the spindle
    meta = dict(vmeta, keys=keys, types=types, frames=[lo, hi], not_evaluated=[], late_keys=[],
                unreadable={}, shapes={"pres.u8": [nf, no]})
    rows, _, _ = check(meta, mw, pres, col, ch, cfg, rng=(lo, hi))
    for code in ("G0", "G8", "G10", "ZAX", "FONT"):
        expect("v3 C1 + GEN grid", rows, code, True)
    got9 = [r for r in rows if r[0] == "G9"]
    out.append((bool(got9), "v3 C1 G9 (v3 shafts are centred +Z construction, the Unit 3 "
                "known-bad shape; GEN tails judged on the GEN dump): %s"
                % (("PASS " if got9[0][1] else "FAIL ") + got9[0][2][:300] if got9 else "no row")))
    expect("v3 C1 cards without geometry", rows, "G11", False)

    def mutated(fn, c=None):
        m2, p2, c2 = mw.copy(), pres.copy(), col.copy()
        fn(m2, p2, c2)
        return check(meta, m2, p2, c2, ch, c or cfg, rng=(lo, hi))[0]

    def tilt(m2, p2, c2):
        th = math.radians(5)
        R = np.array([[1, 0, 0], [0, math.cos(th), -math.sin(th)], [0, math.sin(th), math.cos(th)]])
        m2[:, gi, :, :3] = np.einsum("ij,fjk->fik", R, m2[:, gi, :, :3])
    expect("tilted grid", mutated(tilt), "G8", False)
    expect("grid off hub 0.038", mutated(lambda m2, p2, c2: m2.__setitem__(
        (slice(None), gi, 2, 3), m2[:, gi, 2, 3] + 0.038)), "G9", False)
    def dip(m2, p2, c2):
        c2[400:430, gi, 3] = 0.1
    expect("grid dims mid-subject", mutated(dip), "G10", False)
    def gone(m2, p2, c2):
        p2[300, gi] = 0
    expect("grid missing one subject frame", mutated(gone), "G10", False)
    zi = keys.index(Z_REF)
    ki, kj = keys.index(KIT_SP), keys.index(KIT_INST)
    def early_z(m2, p2, c2):
        m2[40:57, zi] = m2[57, zi]; p2[40:57, zi] = 1; c2[40:57, zi] = c2[57, zi]
    def no_z(m2, p2, c2):
        for n in keys:
            if Z_PAT.search(n):
                p2[:, keys.index(n)] = 0
    def kit_on(k, f0):
        def fn(m2, p2, c2):
            m2[f0 - 1:, k, :, :3] = np.eye(3) * cfg["size"]; m2[f0 - 1:, k, :, 3] = cfg["hub"]
            p2[f0 - 1:, k] = 1; c2[f0 - 1:, k, 3] = 1.0
        return fn
    def both(*fns):
        def fn(m2, p2, c2):
            for g in fns:
                g(m2, p2, c2)
        return fn
    T = dict(cfg, z_axis=True)
    # z_axis false (live): story Z from f58 is the right film; kit Z must never draw
    expect("z_axis false: real v3 story Z from f58, kit Z undrawn", rows, "ZAX", True)
    expect("z_axis false: story Z drawn from f41 (before intro f58)", mutated(early_z), "ZAX", False)
    expect("z_axis false: kit GridZ spindle drawn from f1", mutated(kit_on(ki, 1)), "ZAX", False)
    expect("z_axis false: kit z spindle instancer drawn from f58", mutated(kit_on(kj, 58)), "ZAX", False)
    expect("z_axis false: Z never drawn in C1", mutated(no_z), "ZAX", False)
    # z_axis true: kit Z allowed from the intro, never before; story Z rule unchanged
    expect("z_axis true: real v3 story Z from f58", mutated(lambda *a: None, T), "ZAX", True)
    expect("z_axis true: story Z drawn from f41", mutated(early_z, T), "ZAX", False)
    expect("z_axis true: kit spindle from f58 only", mutated(both(no_z, kit_on(ki, 58)), T), "ZAX", True)
    expect("z_axis true: kit spindle from f1", mutated(kit_on(ki, 1), T), "ZAX", False)
    expect("z_axis true: Z never drawn in C1", mutated(no_z, T), "ZAX", False)
    def bad_pres(m2, p2, c2):
        p2[100, 5] = 255
    expect("presence 255 (unreadable) in GEN", mutated(bad_pres), "G0", False)
    def nan_mw(m2, p2, c2):
        m2[100, 5, 0, 3] = np.nan
    expect("NaN world matrix", mutated(nan_mw), "G0", False)
    meta2 = dict(meta, keys=raw_keys, types=dict({k: vmeta["types"].get(k, "MESH") for k in raw_keys},
                                                  **{KIT_INST: "EMPTY"}))
    expect("v3 desk-word keys present despite omit", check(meta2, mw, pres, col, ch, cfg, rng=(lo, hi))[0],
           "FONT", False)
    cfg2 = dict(cfg); cfg2["desk_words"] = {"decision": None, "words": {"WORDS": {}}}
    expect("unmerged Fraunces", check(meta, mw, pres, col, ch, cfg2, rng=(lo, hi),
           font_census={"Fraunces_700Bold": "//../fonts/Fraunces_700Bold.ttf"})[0], "FONT", False)
    expect("merged Fraunces", check(meta, mw, pres, col, ch, cfg2, rng=(lo, hi),
           font_census={"Fraunces_700Bold": "//../fonts/" + MERGED_FONT})[0], "FONT", True)

    # ---- Unit 3 synthetic probes, Unit 4 config (hub/size from the fixture above)
    def smeta_for(keys, nf):
        return dict(eval_mode="depsgraph", not_evaluated=[], late_keys=[], unreadable=[], keys=keys,
                    frames=[1, nf], shapes={"pres.u8": [nf, len(keys)]}, camera_key_exact="Camera",
                    channels=["camera|lens", "camera|sensor_width"], libraries=[])
    zc = dict(cfg, z_axis=False)   # synthetic dumps carry no Z object

    def g9_synth(grid_on, shaft_on, grid_dz=0.0, shaft_dz=0.0, nf=10):
        keys = [GRID_GEN, "Camera", "Shaft | " + cfg["boats"][0]]
        smw = np.zeros((nf, len(keys), 3, 4))
        for j in range(len(keys)):
            smw[:, j, 0, 0] = smw[:, j, 1, 1] = smw[:, j, 2, 2] = 1.0
        smw[:, 0, :, :3] *= cfg["size"]
        smw[:, 0, :, 3] = np.array(cfg["hub"]) + [0, 0, grid_dz]
        smw[:, 2, :, 3] = np.array(cfg["hub"]) + [0, 0, shaft_dz]
        sch = np.zeros((nf, 2)); sch[:, 0] = 35.0; sch[:, 1] = 36.0
        spres = np.ones((nf, len(keys)), dtype=np.uint8)
        spres[:, 0] = 1 if grid_on else 0
        spres[:, 2] = 1 if shaft_on else 0
        return check(smeta_for(keys, nf), smw, spres, np.ones((nf, len(keys), 4)), sch, zc, rng=(1, nf))[0]
    expect("arrowless grid on hub", g9_synth(True, False), "G9", True)
    expect("arrowless grid off hub", g9_synth(True, False, grid_dz=0.038), "G9", False)
    expect("shaft tail off hub", g9_synth(True, True, shaft_dz=0.038), "G9", False)
    expect("shaft tail on hub", g9_synth(True, True), "G9", True)
    expect("shaft tail at hub_u boundary 1e-4 (on)", g9_synth(True, True, shaft_dz=0.9e-4), "G9", True)
    expect("shaft tail 1.2e-4 off (over hub_u)", g9_synth(True, True, shaft_dz=1.2e-4), "G9", False)
    expect("no grid no arrow chunk", g9_synth(False, False), "G9", True)
    expect("arrow without grid", g9_synth(False, True), "G9", False)
    expect("full-unit no hub subject", g9_synth(False, False, nf=UNIT_FRAMES), "G9", False)

    def g9_disjoint(kind, off):
        nf = 12
        keys = [GRID_GEN, "Camera", "Shaft | " + cfg["boats"][0], "Rod | B023 EARLIER"]
        smw = np.zeros((nf, len(keys), 3, 4))
        for j in range(len(keys)):
            smw[:, j, 0, 0] = smw[:, j, 1, 1] = smw[:, j, 2, 2] = 1.0
        smw[:, 0, :, :3] *= cfg["size"]
        smw[:, 0, :, 3] = cfg["hub"]
        smw[:, 2, :, 3] = np.array(cfg["hub"]) + [off, 0, 0]
        smw[:, 3, :, 3] = np.array(cfg["hub"]) + [0.2, 0, off]
        sch = np.zeros((nf, 2)); sch[:, 0] = 35.0; sch[:, 1] = 36.0
        spres = np.zeros((nf, len(keys)), dtype=np.uint8)
        spres[:, 1] = 1
        spres[:6, 0] = 1
        spres[6:, 2 if kind == "shaft" else 3] = 1
        return check(smeta_for(keys, nf), smw, spres, np.ones((nf, len(keys), 4)), sch, zc, rng=(1, nf))[0]
    expect("disjoint shaft tail 0.05 off hub", g9_disjoint("shaft", 0.05), "G9", False)
    expect("disjoint shaft tail on hub", g9_disjoint("shaft", 0.0), "G9", True)
    expect("disjoint rod plane 0.05 off hub", g9_disjoint("rod", 0.05), "G9", False)
    expect("disjoint rod plane on hub", g9_disjoint("rod", 0.0), "G9", True)

    def g11_synth(head_x, shift):
        nf = 10
        keys = [GRID_GEN, "Camera", "Rim | " + cfg["boats"][0], "Head | " + cfg["boats"][1]]
        smw = np.zeros((nf, len(keys), 3, 4))
        for j in range(len(keys)):
            smw[:, j, 0, 0] = smw[:, j, 1, 1] = smw[:, j, 2, 2] = 1.0
        smw[:, 0, :, :3] *= cfg["size"]
        smw[:, 0, :, 3] = cfg["hub"]
        smw[:, 2, :, 3] = [0.0, 0.0, -10.0]
        smw[5, 2, 0, 3] += shift
        smw[:, 3, :, 3] = [head_x, 0.0, -10.0]
        sch = np.zeros((nf, 2)); sch[:, 0] = 35.0; sch[:, 1] = 36.0
        bb = {"Rim | " + cfg["boats"][0]: ((-0.1, -0.1, 0.0), (0.1, 0.1, 0.0))}
        return check(smeta_for(keys, nf), smw, np.ones((nf, len(keys)), dtype=np.uint8),
                     np.ones((nf, len(keys), 4)), sch, zc, rng=(1, nf), bboxes=bb)
    pxu = 35.0 / 36.0 * 1280 / 10.0
    rows, _, _g = g11_synth(0.1 + 7.0 / pxu, 6.2 / pxu)
    expect("settled 7px + moving closer", rows, "G11", False)
    rows, sflags, _g = g11_synth(0.1 + 12.0 / pxu, 6.2 / pxu)
    expect("moving-only clearance", rows, "G11", True)
    out.append((any(f.startswith("G11 ") for f in sflags),
                "moving-only clearance flagged: %s" % (sflags or "no flag")))
    rows, _, _g = g11_synth(0.1 + 12.0 / pxu, 20.0 / pxu)
    expect("moving overlap", rows, "G11", False)
    rows, _, _g = g11_synth(0.1 + 12.0 / pxu, 0.0)
    expect("settled 12px clear", rows, "G11", True)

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
    ap.add_argument("--spec", default=None, help="spec dir (default unit4-build/spec)")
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
        rows, flags, g11 = run(a.dump_dir, a.label, rng, a.blend, a.spec)
    except (GateError, OSError, KeyError, ValueError, TypeError) as e:
        print("cannot judge: %s" % e)
        return 2
    for code, ok, msg in rows:
        print("%s %s %s" % (code, "PASS" if ok else "FAIL", msg))
    for f in flags:
        print("FLAG %s" % f)
    verdict = all(ok for _, ok, _ in rows)
    print("OVERALL %s" % ("PASS" if verdict else "FAIL"))
    if a.json:
        json.dump(dict(job="U4-GATE", verdict="PASS" if verdict else "FAIL",
                       rows=[dict(code=c, ok=o, msg=m) for c, o, m in rows], flags=flags,
                       g11=g11),
                  open(a.json, "w"), indent=1)
    return 0 if verdict else 1


if __name__ == "__main__":
    sys.exit(main())
