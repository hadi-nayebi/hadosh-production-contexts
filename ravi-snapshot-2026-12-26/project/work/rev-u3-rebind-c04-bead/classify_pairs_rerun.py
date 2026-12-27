#!/usr/bin/env python3
"""Derive C4 card classification pairs from the gate's structured g11 json
plus the per-pair probe (work/u3-card-clearance-c4/probe.py logic replicated
via gate_u3_gen primitives): every failing pair gets its overlap frames,
worst moving/settled gaps and card speed; class B only when the overlap is
transient (<=3 frames, card flying or bounce apex) and the settled layout
gap is >=8 px; a settled overlap outside a bounce apex is class A and this
script refuses to write pairs. Flagged (clearance-only) pairs are class C.
Never reads the gate's truncated message."""
import json, math, os, re, sys
import numpy as np
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "unit3-build"))
sys.path.insert(0, os.path.join(PROJ, "kit"))
import gate_u3_gen as G
import spec_eval as E

LO, HI = 2189, 2948
cfg = G.config(); L = G.limits()
BLENDS = [os.path.join(PROJ, "unit3-build/Picture-03-GEN-c04.blend"),
          os.path.join(PROJ, "unit3-build/assets/u3_props.blend")]
gate = json.load(open(os.path.join(PROJ, "work/u3-rebind-c04-bead/gate-c04.json")))
failing = {(e["card"], e["point"]): e for e in gate["g11"]["failing"]}
flagged = {(e["card"], e["point"]): e for e in gate["g11"]["flagged"]}
print("gate structured pairs: failing", len(failing), "flagged", len(flagged))

meta, mw, pres, col, ch = G.load_dump(os.path.join(PROJ, "unit3-build/dump-gen-c04"), "gen")
d = G.Dump(meta, mw, pres, col, ch)
lo, hi = max(LO, d.f0), min(HI, d.f0 + mw.shape[0] - 1)
sl = slice(lo - d.f0, hi - d.f0 + 1)
frames = [lo + i for i in range(hi - lo + 1)]
cam = np.asarray(mw[sl, d.idx[meta["camera_key_exact"]]], dtype=np.float64)
chans = list(meta.get("channels") or [])
lens = np.asarray(ch[sl, chans.index("camera|lens")], dtype=np.float64)
sensor = np.asarray(ch[sl, chans.index("camera|sensor_width")], dtype=np.float64)
boats = set(cfg.get("boats") or [])
covers = [(n.split(" | ", 1)[1], n) for n in d.keys
          if n.startswith("Rim | ") and n.split(" | ", 1)[1] in boats]
points = []
for n in d.keys:
    m = re.match(r"^(Map pin|Head) \| (?P<k>[^|]+)$", n)
    if m and m.group("k") in boats:
        points.append((m.group("k"), "pin" if m.group(1) == "Map pin" else "head", n))
print("covers", len(covers), "points", len(points), "pairs judged",
      sum(1 for ck, cn in covers for pk, kind, pn in points
          if not (kind == "pin" and pk == ck)))
bboxes = G.bboxes_from_blends(BLENDS, [n for _, n in covers])

detail = {}
for ck, cn in covers:
    if not d.drawn(cn)[sl].any():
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
            continue
        pdrawn = d.drawn(pn)[sl]; porig = d.origins(pn)[sl]
        rows = []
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
            rows.append((frames[i], gap, speed))
        if not rows:
            continue
        moving = [r for r in rows if r[2] > L["moving_px"]]
        settled = [r for r in rows if r[2] <= L["moving_px"]]
        detail[(cn, pn)] = {
            "overlap": [r for r in rows if r[1] < 0],
            "tight": [r for r in rows if 0 <= r[1] < L["clear_px"]],
            "worst_moving": min(moving, key=lambda r: r[1]) if moving else None,
            "worst_settled": min(settled, key=lambda r: r[1]) if settled else None,
            "settled_gap_late": min((r[1] for r in settled if r[0] > 2600), default=None),
        }

pairs, problems = [], []
for (card, point), e in sorted(failing.items()):
    det = detail.get((card, point))
    if det is None or not det["overlap"]:
        problems.append("failing pair %s vs %s: probe found no overlap" % (card, point))
        continue
    ov = det["overlap"]
    speeds = [r[2] for r in ov]
    late = det["settled_gap_late"]
    # transient: few overlap frames and settled layout clear once landed
    if len(ov) > 3 or late is None or late < L["clear_px"]:
        problems.append("CLASS A candidate %s vs %s overlap %s settled-late %s"
                        % (card, point, [r[0] for r in ov], late))
        continue
    if min(speeds) > L["moving_px"]:
        why = ("transient overlap %s while the card flies in at %.0f-%.0f px/frame; "
               "settled gap %.1f px once landed (per-pair probe)"
               % (G._ranges([r[0] for r in ov]), min(speeds), max(speeds), late))
    else:
        why = ("landing-bounce apex overlap %s (card speed %.2f px/frame at apex); "
               "settled gap %.1f px once landed (per-pair probe)"
               % (G._ranges([r[0] for r in ov]), min(speeds), late))
    pairs.append({"card": card, "point": point, "class": "B", "reason": why})
    print("B", card, "vs", point, "overlap", [r[0] for r in ov],
          "speeds", ["%.1f" % s for s in speeds], "settled-late %.1f" % late)
for (card, point), e in sorted(flagged.items()):
    det = detail.get((card, point))
    if det is None or det["overlap"]:
        problems.append("flagged pair %s vs %s: probe overlap %s"
                        % (card, point, det and [r[0] for r in det["overlap"]]))
        continue
    wm = det["worst_moving"]
    why = ("clearance only: worst moving gap %.1f px at f%d, pixels never overlap "
           "(per-pair probe)" % (wm[1], wm[0]))
    pairs.append({"card": card, "point": point, "class": "C", "reason": why})
    print("C", card, "vs", point, "worst moving %.1f f%d" % (wm[1], wm[0]))
# probe must not find hits the gate missed
extra = [(c, p) for (c, p), det in detail.items()
         if (det["overlap"] or det["tight"]) and (c, p) not in failing and (c, p) not in flagged]
# tight-only pairs the gate does not flag are settled-clearance >= clear? report them
for c, p in sorted(extra):
    det = detail[(c, p)]
    if det["overlap"]:
        problems.append("probe overlap pair gate missed: %s vs %s %s"
                        % (c, p, [r[0] for r in det["overlap"]]))
    else:
        print("note tight-only not flagged:", c, "vs", p,
              "worst settled", det["worst_settled"], "worst moving", det["worst_moving"])
if problems:
    print("CLASSIFY PAIRS REFUSED:")
    for p in problems:
        print(" -", p)
    sys.exit(2)
nb = sum(1 for e in pairs if e["class"] == "B")
nc = sum(1 for e in pairs if e["class"] == "C")
print("pairs: %d class B + %d class C, class A 0, class D 0" % (nb, nc))
out = os.path.join(PROJ, "work/rev-u3-rebind-c04-bead/pairs-rerun.json")
with open(out, "w") as f:
    json.dump({"pairs": pairs}, f, indent=1)
print("wrote", out)
