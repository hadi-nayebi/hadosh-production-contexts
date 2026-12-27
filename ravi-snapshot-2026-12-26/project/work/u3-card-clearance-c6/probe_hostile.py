#!/usr/bin/env python3
"""Per-pair G11 detail for Unit 3 chunk C5 (and refusal for C6).

Replicates gate_u3_gen G11 exactly (bbox rects, settled/moving split at
2 px/frame, clear 8 px), enumerating EVERY cover x point pair -- never
the gate message's truncated failing list.  Classification per
SCREENSHOT-TRACE G4 / U3-CARD-CLEARANCE-C4:
  A settled pixel overlap while the layout is meant to be read
    (settled overlap >=3 consecutive frames, or a settled overlap with
    the card settled for the whole surrounding +-5 frame window);
  B transient pixel overlap (card moving, or an isolated settled apex
    inside a fly-in / landing-bounce episode);
  C clearance only (no overlap, worst gap < 8 px);
  D other (none expected; a subject that cannot be judged refuses).
Refuses by name (rc 2) if the chunk GEN dump is absent, the dump does
not cover the chunk range, or the subject census is not 12 covers x
24 points drawn in range.  Read-only: writes nothing.
Usage: probe.py c05 | c06
"""
import hashlib, math, os, re, sys
import numpy as np
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "unit3-build"))
sys.path.insert(0, os.path.join(PROJ, "kit"))
import gate_u3_gen as G
import spec_eval as E

CHUNKS = {"c05": (2949, 3461), "c06": (3462, 4084), "c99": (3462, 4084)}

def refuse(msg):
    print("REFUSED by name: %s" % msg)
    return 2

def analyse(chunk, label):
    lo_r, hi_r = CHUNKS[chunk]
    dump_dir = os.path.join(PROJ, "unit3-build/dump-gen-%s" % chunk)
    if not os.path.isdir(dump_dir):
        return None, "chunk %s GEN dump absent: %s does not exist; " \
            "card clearance NOT proven for %s" % (chunk, dump_dir, chunk)
    cfg = G.config(); L = G.limits()
    blends = [os.path.join(PROJ, "unit3-build/Picture-03-GEN-%s.blend" % chunk),
              os.path.join(PROJ, "unit3-build/assets/u3_props.blend")]
    for b in blends:
        if not os.path.isfile(b):
            return None, "blend absent: %s" % b
    meta, mw, pres, col, ch = G.load_dump(dump_dir, label)
    d = G.Dump(meta, mw, pres, col, ch)
    if d.f0 > lo_r or d.f0 + mw.shape[0] - 1 < hi_r:
        return None, "dump %s frames %d-%d do not cover chunk %s %d-%d" % (
            dump_dir, d.f0, d.f0 + mw.shape[0] - 1, chunk, lo_r, hi_r)
    if label == "gen":
        sha = hashlib.sha256(open(blends[0], "rb").read()).hexdigest()
        if sha != meta.get("sha256_before"):
            return None, "GEN blend sha %s != dump header sha256_before %s" % (
                sha, meta.get("sha256_before"))
        print("gen blend sha256 == dump header: %s" % sha)
    sl = slice(lo_r - d.f0, hi_r - d.f0 + 1)
    frames = list(range(lo_r, hi_r + 1))
    cam = np.asarray(mw[sl, d.idx[meta["camera_key_exact"]]], dtype=np.float64)
    chans = list(meta.get("channels") or [])
    lens = np.asarray(ch[sl, chans.index("camera|lens")], dtype=np.float64)
    sensor = np.asarray(ch[sl, chans.index("camera|sensor_width")],
                         dtype=np.float64)
    boats = set(cfg.get("boats") or [])
    covers = [(n.split(" | ", 1)[1], n) for n in d.keys
              if n.startswith("Rim | ") and n.split(" | ", 1)[1] in boats]
    points = []
    for n in d.keys:
        m = re.match(r"^(Map pin|Head) \| (?P<k>[^|]+)$", n)
        if m and m.group("k") in boats:
            points.append((m.group("k"),
                           "pin" if m.group(1) == "Map pin" else "head", n))
    if len(covers) != 12 or len(points) != 24:
        return None, "subject census %d covers x %d points, expected 12x24" % (
            len(covers), len(points))
    bboxes = G.bboxes_from_blends(blends, [n for _, n in covers])
    pairs, hits = 0, []
    worst_settled = worst_moving = None
    for ck, cn in covers:
        if not d.drawn(cn)[sl].any():
            return None, "cover %s never drawn in %s range" % (cn, chunk)
        lo3, hi3 = [np.array(v, dtype=np.float64) for v in bboxes[cn]]
        corners = np.array([[x, y, z] for x in (lo3[0], hi3[0])
                            for y in (lo3[1], hi3[1]) for z in (lo3[2], hi3[2])])
        cmw = np.asarray(mw[sl, d.idx[cn]], dtype=np.float64)
        rects, centres = {}, {}
        for i in np.where(d.drawn(cn)[sl])[0]:
            world = corners @ cmw[i, :, :3].T + cmw[i, :, 3]
            cm = np.vstack([cam[i], [0, 0, 0, 1]])
            px = [E.project(cm, p, lens[i], sensor[i]) for p in world]
            if any(p is None for p in px):
                return None, "cover %s corner unprojectable at f%d" % (
                    cn, frames[i])
            px = np.array(px)
            rects[i] = (px[:, 0].min(), px[:, 1].min(),
                        px[:, 0].max(), px[:, 1].max())
            centres[i] = px.mean(axis=0)
        speed = {i: (float(np.linalg.norm(centres[i] - centres[i - 1]))
                     if i - 1 in centres else 0.0) for i in rects}
        for pk, kind, pn in points:
            if kind == "pin" and pk == ck:
                continue
            pairs += 1
            rows = []
            for i, r in rects.items():
                if not d.drawn(pn)[sl][i]:
                    continue
                cm = np.vstack([cam[i], [0, 0, 0, 1]])
                p = E.project(cm, d.origins(pn)[sl][i], lens[i], sensor[i])
                if p is None:
                    continue
                dx = max(r[0] - p[0], p[0] - r[2], 0.0)
                dy = max(r[1] - p[1], p[1] - r[3], 0.0)
                gap = math.hypot(dx, dy)
                if dx == 0.0 and dy == 0.0:
                    gap = -min(p[0] - r[0], r[2] - p[0],
                               p[1] - r[1], r[3] - p[1])
                if not math.isfinite(gap):
                    return None, "non-finite gap %s vs %s f%d" % (
                        cn, pn, frames[i])
                rows.append((frames[i], gap, speed[i]))
            if not rows:
                return None, "pair %s vs %s judged on zero frames" % (cn, pn)
            moving = [r for r in rows if r[2] > L["moving_px"]]
            settled = [r for r in rows if r[2] <= L["moving_px"]]
            wm = min(moving, key=lambda r: r[1]) if moving else None
            ws = min(settled, key=lambda r: r[1]) if settled else None
            for cand, cur in ((ws, "settled"), (wm, "moving")):
                if cand is None:
                    continue
                rec = (cand[1], cn, pn, cand[0], cand[2])
                if cur == "settled" and (worst_settled is None
                                         or rec[0] < worst_settled[0]):
                    worst_settled = rec
                if cur == "moving" and (worst_moving is None
                                        or rec[0] < worst_moving[0]):
                    worst_moving = rec
            overlap = [r for r in rows if r[1] < 0]
            tight = [r for r in rows if 0 <= r[1] < L["clear_px"]]
            if not overlap and not tight:
                continue
            # classify
            if overlap:
                settled_ov = [r[0] for r in overlap
                              if r[2] <= L["moving_px"]]
                run = best = 0; prev = None
                for f in settled_ov:
                    run = run + 1 if prev is not None and f == prev + 1 else 1
                    best = max(best, run); prev = f
                at_rest = any(
                    all(speed.get(i, 0.0) <= L["moving_px"]
                        for i in range(f - lo_r - 5, f - lo_r + 6)
                        if i in speed)
                    for f in settled_ov)
                cls = "A" if (best >= 3 or at_rest) else "B"
            else:
                cls = "C"
            hits.append((cls, cn, pn, [r[0] for r in overlap],
                         [r[0] for r in tight], wm, ws))
    print("== %s %s: %d covers x %d points, %d pairs judged, "
          "frames %d-%d ==" % (chunk, label, len(covers), len(points),
                               pairs, lo_r, hi_r))
    for name, w in (("settled", worst_settled), ("moving", worst_moving)):
        if w:
            print("worst %s gap overall: %.1f px (%s vs %s f%d, "
                  "card speed %.2f px/f)" % (name, w[0], w[1], w[2],
                                             w[3], w[4]))
        else:
            print("worst %s gap overall: no %s frames" % (name, name))
    from collections import Counter
    print("hit pairs by class:", dict(Counter(h[0] for h in hits)),
          "total", len(hits))
    for cls, cn, pn, ov, tight, wm, ws in hits:
        print("class %s %s vs %s" % (cls, cn, pn))
        print("  overlap frames: %s" % (G._ranges(ov) or "none"))
        print("  tight(<8px, no overlap) frames: %s"
              % (G._ranges(tight) or "none"))
        if wm:
            print("  worst moving: %.1f px at f%d, card speed %.1f px/f"
                  % (wm[1], wm[0], wm[2]))
        if ws:
            print("  worst settled: %.1f px at f%d, card speed %.2f px/f"
                  % (ws[1], ws[0], ws[2]))
    return hits, None

def main():
    if len(sys.argv) != 2 or sys.argv[1] not in CHUNKS:
        return refuse("usage: probe.py c05|c06")
    chunk = sys.argv[1]
    for label in ("gen", "v6"):
        hits, err = analyse(chunk, label)
        if err:
            return refuse(err)
    return 0

if __name__ == "__main__":
    sys.exit(main())
