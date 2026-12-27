#!/usr/bin/env python3
"""Census BEFORE (G11 design applied, labels still front-plane):
every card vs every Head/Map pin, label-to-own-tip distance, label-label
overlap, leader drawn counts + fan geometry per frame."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import labels_common as C

basis = C.Basis()
points = basis.points()
print("basis frames", C.NF, "boats", len(C.BOATS), "points", len(points))

rects, centres, valids = {}, {}, {}
nfail = 0
for boat in C.BOATS:
    rect, centre, valid, speed = basis.card_rect(boat)
    pairs = C.judge_rect(rect, valid, speed, points)
    rects[boat], centres[boat], valids[boat] = rect, centre, valid
    s, mv = C.worst(pairs)
    fails = [(pn, r) for pn, r in pairs.items()
             if ("settled" in r and r["settled"][0] < 8.0)
             or ("moving" in r and r["moving"][0] < 0.0)]
    nfail += len(fails)
    print(f"CARD {boat}: drawn {int(valid.sum())} worst settled {s:.1f} moving {mv:.1f} "
          f"failing pairs {len(fails)}")
    for pn, r in sorted(fails, key=lambda kv: min(v[0] for v in kv[1].values())):
        print(f"  FAIL {boat} vs {pn}: " +
              " ".join(f"{k} {v[0]:.1f}@f{v[1]}" for k, v in sorted(r.items())))
print("total failing card-point pairs (G11 classes)", nfail)

# label centre to own pin/head, settled stage frames
for fr in (150, 613, 680, 1000, 1298, 1501, 1962):
    print(f"frame {fr}: boat centre_px rect_w rect_h own_pin_px dist_centre_pin gap_own_pin gap_own_head")
    for boat in C.BOATS:
        i = fr - 1
        pin_px, pin_v = basis.point_px(f"Map pin | {boat}")
        head_px, head_v = basis.point_px(f"Head | {boat}")
        r = rects[boat][i]; c = centres[boat][i]
        print(f"  {boat} drawn={bool(valids[boat][i])} c=({c[0]:.0f},{c[1]:.0f}) "
              f"w={r[2]-r[0]:.0f} h={r[3]-r[1]:.0f} pin=({pin_px[i][0]:.0f},{pin_px[i][1]:.0f}) "
              f"dist={np.linalg.norm(c-pin_px[i]):.0f} "
              f"gap_pin={C.gap_rect_point(rects[boat][i:i+1], pin_px[i:i+1])[0]:.1f} "
              f"gap_head={C.gap_rect_point(rects[boat][i:i+1], head_px[i:i+1])[0]:.1f}")

# label-label rect overlap (settled: both drawn)
print("label-label worst overlaps:")
rows = []
for a_i, a in enumerate(C.BOATS):
    for b in C.BOATS[a_i + 1:]:
        m = valids[a] & valids[b]
        if not m.any():
            continue
        ra, rb = rects[a], rects[b]
        dx = np.maximum(np.maximum(rb[:, 0] - ra[:, 2], ra[:, 0] - rb[:, 2]), 0.0)
        dy = np.maximum(np.maximum(rb[:, 1] - ra[:, 3], ra[:, 1] - rb[:, 3]), 0.0)
        gap = np.hypot(dx, dy)
        inside = (dx == 0) & (dy == 0)
        gap[inside] = -np.minimum(np.minimum(ra[inside, 2], rb[inside, 2]) - np.maximum(ra[inside, 0], rb[inside, 0]),
                                   np.minimum(ra[inside, 3], rb[inside, 3]) - np.maximum(ra[inside, 1], rb[inside, 1]))
        i = int(np.argmin(np.where(m, gap, np.inf)))
        rows.append((float(gap[i]), a, b, i + 1))
for g, a, b, fr in sorted(rows)[:12]:
    print(f"  {a} vs {b}: gap {g:.1f}@f{fr}")

# leaders census from spec + drawn presence
spec = json.load(open(os.path.join(C.ROOT, "unit4-build/spec/leaders.json")))
items = spec["items"] + spec["more_items"]
print("leaders in spec", len(items),
      "items", len(spec["items"]), "more_items", len(spec["more_items"]))
counts = np.zeros(C.NF, dtype=int)
fine_counts = np.zeros(C.NF, dtype=int)
for it in items:
    try:
        dr = basis.drawn(it["id"])
    except KeyError:
        # C3 presence from v3; early threads absent in c02 dump keys? drawn() needs all dumps
        dr = np.zeros(C.NF, dtype=bool)
        v3 = basis._v3
        if it["id"] in v3[5].idx:
            dr = v3[5].drawn(it["id"])[:C.NF]
        g1 = basis._g1
        if it["id"] in g1[5].idx:
            dr[:680] = g1[5].drawn(it["id"])[:680]
    counts += dr
    if it["id"].startswith("B039 | Fine leader"):
        fine_counts += dr
    idx = np.nonzero(dr)[0]
    print(f"  {it['id']}: from {it['from']['obj']} to {it['to']['obj']} "
          f"drawn {len(idx)}" + (f" f{idx[0]+1}-{idx[-1]+1}" if len(idx) else ""))
for label, arr in (("all leaders", counts), ("fine leaders", fine_counts)):
    runs = []
    s = None
    for i, v in enumerate(arr):
        if s is None or v != arr[s]:
            if s is not None:
                runs.append((s + 1, i, int(arr[s])))
            s = i
    runs.append((s + 1, C.NF, int(arr[s])))
    print(label, "count runs", runs)
    print(label, "max drawn", int(arr.max()), "frames >=5 drawn", int((arr >= 5).sum()),
          "frames >=10 drawn", int((arr >= 10).sum()))

# fan geometry at f1501: fine leader endpoints pin -> word centre
fr = 1501; i = fr - 1
froms, tos, lens = [], [], []
for boat in C.BOATS:
    pin_px, _ = basis.point_px(f"Map pin | {boat}")
    froms.append(pin_px[i]); tos.append(centres[boat][i])
    lens.append(float(np.linalg.norm(centres[boat][i] - pin_px[i])))
froms, tos = np.array(froms), np.array(tos)
print(f"f{fr} fine leaders drawn {int(fine_counts[i])} mean length px {np.mean(lens):.0f} "
      f"min {np.min(lens):.0f} max {np.max(lens):.0f}")
print(f"f{fr} from-points spread x {froms[:,0].min():.0f}-{froms[:,0].max():.0f} "
      f"y {froms[:,1].min():.0f}-{froms[:,1].max():.0f}; "
      f"to-points spread x {tos[:,0].min():.0f}-{tos[:,0].max():.0f} "
      f"y {tos[:,1].min():.0f}-{tos[:,1].max():.0f}")
print("CENSUS DONE")
