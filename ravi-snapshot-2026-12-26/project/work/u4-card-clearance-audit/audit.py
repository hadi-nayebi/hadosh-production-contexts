#!/usr/bin/env python3
"""Card-clearance classification (G11 classes A/B/C) over a dump.

Same geometry as unit3-build/gate_u3_gen.py G11 (Rim | <boat> mesh-bbox
rect projected through the dump camera vs Map pin / Head origins, own
pin exempt, own head checked; drawn = pres>0, colour alpha>0.05, max
world scale>0.01; moving = card centre speed >2 px/frame; clear=8 px),
plus the A/B/C classification of U3-CARD-CLEARANCE-C4 (SCREENSHOT-TRACE
G4): A settled pixel overlap while the layout is meant to be read;
B transient fly-over / landing-bounce overlap; C clearance only,
pixels clear.  Resting frame = card speed <=2 px/frame and no moving
frame within 15 frames (the C4 bounce apex f2584 reads speed 0 with
moving frames either side).  Class A = overlap on a resting frame OR
one overlap run of >=30 frames (1 s: sustained occlusion while the
layout is read, e.g. a slow camera dolly; C4 fly-over runs were
1-2 frames); other overlap is class B; no overlap but gap<8 is
class C.  Drawn frames whose card corners are behind the camera
plane (project() depth<=0.1, the gate's own skip) are named in the
census as behind-camera, never judged as clearance.
A pair that cannot be classified (no resting frame judged, missing
geometry, non-finite or unprojectable drawn frame) refuses by name.

  audit.py --known-bad   Unit 3 C4 GEN: must reproduce 19 B + 5 C, 0 A
  audit.py --u4          Unit 4 dump v3, frames 1-1962, census first
"""
import argparse, csv, json, math, os, re, sys
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "unit3-build"))
sys.path.insert(0, os.path.join(PROJ, "kit"))
import gate_u3_gen as G          # noqa: E402  Dump/load_dump/bboxes/limits
import spec_eval as E            # noqa: E402  project()

L = G.limits()                   # clear_px 8, moving_px 2 (one source)
REST_QUIET = 15                  # frames from any moving frame = resting
SUSTAINED = 30                   # overlap run frames = class A


def spans(frames):
    if not frames:
        return "never"
    out, s, p = [], frames[0], frames[0]
    for f in frames[1:]:
        if f == p + 1:
            p = f
        else:
            out.append((s, p)); s = p = f
    out.append((s, p))
    return ",".join("f%d" % a if a == b else "f%d-%d" % (a, b) for a, b in out)


def classify(dump_dir, label, lo, hi, boats, blends):
    """Returns (census_lines, pair_rows, refusals). pair_rows: dicts for
    every judged pair; class in A/B/C/clear."""
    meta, mw, pres, col, ch = G.load_dump(dump_dir, label)
    d = G.Dump(meta, mw, pres, col, ch)
    refusals = []
    if meta.get("eval_mode") != "depsgraph":
        refusals.append("eval_mode %r != depsgraph" % meta.get("eval_mode"))
    lo, hi = max(lo, d.f0), min(hi, d.f0 + mw.shape[0] - 1)
    sl = slice(lo - d.f0, hi - d.f0 + 1)
    frames = [lo + i for i in range(hi - lo + 1)]

    covers = [(b, "Rim | " + b) for b in boats]
    points = []
    for b in boats:
        points.append((b, "pin", "Map pin | " + b))
        points.append((b, "head", "Head | " + b))
    for _, n in covers + [(b, n) for b, _, n in points]:
        if n not in d.idx:
            refusals.append("%s absent from dump" % n)
    if refusals:
        return [], [], refusals
    cam_name = meta.get("camera_key_exact")
    if cam_name not in d.idx or ch is None:
        return [], [], ["no dump camera/channels: cannot judge"]
    cam = np.asarray(mw[sl, d.idx[cam_name]], dtype=np.float64)
    chans = list(meta.get("channels") or [])
    lens = np.asarray(ch[sl, chans.index("camera|lens")], dtype=np.float64)
    sensor = np.asarray(ch[sl, chans.index("camera|sensor_width")],
                        dtype=np.float64)
    for nm, a in (("camera", cam), ("lens", lens), ("sensor", sensor)):
        if not np.isfinite(a).all():
            refusals.append("%s non-finite in range" % nm)
    bboxes = G.bboxes_from_blends(blends, [n for _, n in covers])
    for _, n in covers:
        if n not in bboxes:
            refusals.append("%s: no geometry in supplied blends" % n)
    if refusals:
        return [], [], refusals

    census, rows = [], []
    for ck, cn in covers:
        lo3, hi3 = [np.array(v, dtype=np.float64) for v in bboxes[cn]]
        corners = np.array([[x, y, z] for x in (lo3[0], hi3[0])
                            for y in (lo3[1], hi3[1]) for z in (lo3[2], hi3[2])])
        cmw = np.asarray(mw[sl, d.idx[cn]], dtype=np.float64)
        if not np.isfinite(cmw).all():
            refusals.append("%s non-finite world matrix" % cn)
            continue
        cdrawn = d.drawn(cn)[sl]
        rects, centres, behind = {}, {}, []
        for i in np.where(cdrawn)[0]:
            world = corners @ cmw[i, :, :3].T + cmw[i, :, 3]
            cm = np.vstack([cam[i], [0, 0, 0, 1]])
            px = [E.project(cm, p, lens[i], sensor[i]) for p in world]
            if any(p is None for p in px):
                behind.append(frames[i])   # behind camera plane: not visible
                continue
            px = np.array(px)
            rects[i] = (px[:, 0].min(), px[:, 1].min(),
                        px[:, 0].max(), px[:, 1].max())
            centres[i] = px.mean(axis=0)
        drawn_f = [frames[i] for i in sorted(rects)]
        census.append("%s drawn %s (%d frames)%s"
                      % (cn, spans(drawn_f), len(drawn_f),
                         "; behind camera %s (%d frames)"
                         % (spans(behind), len(behind)) if behind else ""))
        if not rects:
            refusals.append("%s never drawn in f%d-%d: card unjudged"
                            % (cn, lo, hi))
            continue
        speed = {i: (float(np.linalg.norm(centres[i] - centres[i - 1]))
                     if i - 1 in centres else 0.0) for i in rects}
        moving_idx = sorted(i for i in rects if speed[i] > L["moving_px"])
        def resting(i):
            return speed[i] <= L["moving_px"] and all(
                abs(i - m) > REST_QUIET for m in moving_idx)
        for pk, kind, pn in points:
            if kind == "pin" and pk == ck:
                continue
            pdrawn = d.drawn(pn)[sl]
            porig = d.origins(pn)[sl]
            if not np.isfinite(porig).all():
                refusals.append("%s non-finite origin" % pn)
                continue
            pr = []          # (frame, gap, speed, resting)
            for i, r in rects.items():
                if not pdrawn[i]:
                    continue
                cm = np.vstack([cam[i], [0, 0, 0, 1]])
                p = E.project(cm, porig[i], lens[i], sensor[i])
                if p is None:
                    continue       # point behind camera plane: not visible
                dx = max(r[0] - p[0], p[0] - r[2], 0.0)
                dy = max(r[1] - p[1], p[1] - r[3], 0.0)
                gap = math.hypot(dx, dy)
                if dx == 0.0 and dy == 0.0:
                    gap = -min(p[0] - r[0], r[2] - p[0],
                               p[1] - r[1], r[3] - p[1])
                pr.append((frames[i], gap, speed[i], resting(i)))
            if not pr:
                refusals.append("%s vs %s: no co-drawn frame judged"
                                % (cn, pn))
                continue
            overlap = [r for r in pr if r[1] < 0]
            tight = [r for r in pr if 0 <= r[1] < L["clear_px"]]
            rest = [r for r in pr if r[3]]
            worst = min(pr, key=lambda r: r[1])
            worst_rest = min(rest, key=lambda r: r[1]) if rest else None
            runs, run = [], 0
            prev = None
            for r in overlap:
                run = run + 1 if prev is not None and r[0] == prev + 1 else 1
                runs.append(run); prev = r[0]
            max_run = max(runs) if runs else 0
            if overlap and not rest:
                refusals.append("%s vs %s: overlap %s but no resting "
                                "frame judged; A/B unclassifiable"
                                % (cn, pn, spans([r[0] for r in overlap])))
                cls = "D"
            elif overlap and (any(r[3] for r in overlap)
                              or max_run >= SUSTAINED):
                cls = "A"
            elif overlap:
                cls = "B"
            elif tight:
                cls = "C"
            else:
                cls = "clear"
            rows.append(dict(card=cn, point=pn, cls=cls,
                             overlap_frames=spans([r[0] for r in overlap]),
                             tight_frames=spans([r[0] for r in tight]),
                             worst_gap=round(worst[1], 1),
                             worst_frame=worst[0],
                             worst_speed=round(worst[2], 1),
                             resting_gap=(round(worst_rest[1], 1)
                                          if worst_rest else None),
                             resting_frame=(worst_rest[0]
                                            if worst_rest else None),
                             judged=len(pr), resting=len(rest), max_overlap_run=max_run))
    return census, rows, refusals


def report(tag, census, rows, refusals):
    from collections import Counter
    c = Counter(r["cls"] for r in rows)
    print("== %s ==" % tag)
    for line in census:
        print("census:", line)
    print("pairs judged %d: A %d B %d C %d clear %d D %d"
          % (len(rows), c["A"], c["B"], c["C"], c["clear"], c["D"]))
    for r in rows:
        if r["cls"] != "clear":
            print("%s %s vs %s overlap %s tight %s worst %.1f px f%d "
                  "speed %.1f px/f resting gap %s f%s"
                  % (r["cls"], r["card"], r["point"], r["overlap_frames"],
                     r["tight_frames"], r["worst_gap"], r["worst_frame"],
                     r["worst_speed"], r["resting_gap"], r["resting_frame"]))
    if rows:
        w = min((r for r in rows if r["resting_gap"] is not None),
                key=lambda r: r["resting_gap"])
        print("worst resting gap %.1f px: %s vs %s f%s"
              % (w["resting_gap"], w["card"], w["point"], w["resting_frame"]))
    for r in refusals:
        print("REFUSED by name:", r)
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    ap.add_argument("--csv")
    a = ap.parse_args()
    if a.known_bad:
        cfg = G.config()
        census, rows, refusals = classify(
            os.path.join(PROJ, "unit3-build/dump-gen-c04"), "gen",
            2189, 2948, cfg["boats"],
            [os.path.join(PROJ, "unit3-build/Picture-03-GEN-c04.blend"),
             os.path.join(PROJ, "unit3-build/assets/u3_props.blend")])
        c = report("known-bad Unit 3 C4 GEN f2189-2948 (expect A 0 B 19 C 5)",
                   census, rows, refusals)
        ok = c["A"] == 0 and c["B"] == 19 and c["C"] == 5 and not refusals
        print("KNOWN-BAD", "PASS" if ok else "FAIL")
        return 0 if ok else 1
    if a.u4:
        meta = json.load(open(os.path.join(PROJ, "unit4-build/dump/v3.json")))
        keys = meta["keys"]
        def names(pat):
            return {m.group(1) for k in keys
                    for m in [re.match(pat, k)] if m}
        head = names(r"^Head \| ([^|]+)$")
        pin = names(r"^Map pin \| ([^|]+)$")
        word = names(r"^Word \| ([^|]+)$")
        rim = names(r"^Rim \| ([^|]+)$")
        print("census sets: Head %d Map pin %d Word %d Rim %d"
              % (len(head), len(pin), len(word), len(rim)))
        print("census Head==Map pin==Word:", head == pin == word,
              sorted(head))
        print("census Rim extras (not boat cards):", sorted(rim - head))
        print("census boat cards missing Rim:", sorted(head - rim))
        others = [k for k in keys if "card" in k.lower()
                  or k.startswith("Tag |")]
        print("census other card/tag-named objects:", others)
        if not (head == pin == word and head <= rim):
            print("REFUSED by name: boat census sets disagree")
            return 2
        boats = sorted(head, key=lambda b: keys.index("Head | " + b))
        census, rows, refusals = classify(
            os.path.join(PROJ, "unit4-build/dump"), "v3", 1, 1962, boats,
            [os.path.join(PROJ,
                          "unit4-ravi-v2/work/project/opening/"
                          "Picture-04-Ravi-v3.blend")])
        c = report("Unit 4 dump v3 f1-1962", census, rows, refusals)
        if a.csv:
            with open(a.csv, "w", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(rows[0]))
                w.writeheader(); w.writerows(rows)
            print("csv rows", len(rows), a.csv)
        return 2 if refusals else 0
    ap.error("one of --known-bad/--u4 required")


if __name__ == "__main__":
    sys.exit(main())
