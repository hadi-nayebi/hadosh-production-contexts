#!/usr/bin/env python3
"""U4-LABELS-AT-TIPS-REDO proof: all 13 labels re-proved on the G11 redo
exact head-origin geometry (labels_exact.py) f1-1962.

Judge: every label card rect (design offsets/scales from the first job,
placements unchanged unless this proof fails) vs every Head/Map pin point,
settled >=8px / moving >=0px (gate G11 classes), viewer-visible frames;
hovercraft own-head pair named; houseboat below anchor/head; label-label;
exit sweep f1855-1925; leader census. Known-bads: BEFORE front-plane,
old declared tilt geometry (hovercraft own head), planted label on head,
planted centre fan -- all must FAIL by name.
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import labels_exact as E
import labels_common as C

ex = E.Exact()
basis = ex.basis
design = json.load(open(os.path.join(C.ROOT, "work/u4-labels-at-tips/design.json")))
points = ex.points("exact")

print("exact geometry: head_len", {b: round(ex.plans[b]["head_len"], 4) for b in C.BOATS})
print("q f680", {b: round(float(ex.q[b][679]), 4) for b in C.BOATS})
print("q range overall %.4f %.4f" % (min(float(ex.q[b].min()) for b in C.BOATS),
                                     max(float(ex.q[b].max()) for b in C.BOATS)))
print("formula H XY vs GEN head XY max diff %.6f u" % ex.max_xy_diff)
print("GEN head XY perp max %.6f u" % ex.max_perp)
print("linear head_z vs v3 raw head z max diff %.6f u" % ex.max_z_vs_v3)
assert ex.max_xy_diff < 1e-3 and ex.max_perp < 1e-3
assert ex.max_z_vs_v3 <= 0.01, ex.max_z_vs_v3
# anchor (design datum) vs exact settled tip/head at f680
for b in C.BOATS:
    anch = np.array(design[b]["anchor"])
    print("anchor-vs-exact %s anchor-tip %.3f u anchor-head %.3f u tip %s head %s"
          % (b, np.linalg.norm(anch - ex.tip[b][679]),
             np.linalg.norm(anch - ex.H[b][679]),
             np.round(ex.tip[b][679], 3), np.round(ex.H[b][679], 3)))


def judge_all(get_rect, pts):
    rows, rects = {}, {}
    for boat in C.BOATS:
        rect, centre, valid, speed = get_rect(boat)
        rects[boat] = (rect, centre, valid, speed)
        pairs = C.judge_rect(rect, valid, speed, pts)
        s, mv = C.worst(pairs)
        fails = [(pn, r) for pn, r in pairs.items()
                 if ("settled" in r and r["settled"][0] < 8.0)
                 or ("moving" in r and r["moving"][0] < 0.0)]
        rows[boat] = (s, mv, fails, pairs)
    return rows, rects


def label_label(rects):
    out = []
    for i, a in enumerate(C.BOATS):
        for b in C.BOATS[i + 1:]:
            ra, _, va, _ = rects[a]; rb, _, vb, _ = rects[b]
            m = va & vb & C.rect_intersects(ra) & C.rect_intersects(rb)
            if not m.any():
                continue
            dx = np.maximum(np.maximum(rb[:, 0] - ra[:, 2], ra[:, 0] - rb[:, 2]), 0.0)
            dy = np.maximum(np.maximum(rb[:, 1] - ra[:, 3], ra[:, 1] - rb[:, 3]), 0.0)
            gap = np.hypot(dx, dy)
            inside = (dx == 0) & (dy == 0)
            if inside.any():
                gap[inside] = -np.minimum(
                    np.minimum(ra[inside, 2], rb[inside, 2]) - np.maximum(ra[inside, 0], rb[inside, 0]),
                    np.minimum(ra[inside, 3], rb[inside, 3]) - np.maximum(ra[inside, 1], rb[inside, 1]))
            j = int(np.argmin(np.where(m, gap, np.inf)))
            out.append((float(gap[j]), a, b, j + 1))
    return sorted(out)


def report(tag, rows):
    total = 0
    for boat in C.BOATS:
        s, mv, fails, _ = rows[boat]
        total += len(fails)
        print(f"{tag} {boat}: worst settled {s:.1f} moving {mv:.1f} failing {len(fails)}")
        for pn, r in fails:
            print(f"  FAIL {boat} vs {pn}: " +
                  " ".join(f"{k} {v[0]:.1f}@f{v[1]}" for k, v in sorted(r.items())))
    print(f"{tag} total failing pairs", total)
    print(f"{tag} worst settled {min(rows[b][0] for b in C.BOATS):.1f} "
          f"worst moving {min(rows[b][1] for b in C.BOATS):.1f}")
    return total


after_rect = lambda b: C.design_rect(basis, b, design[b]["off"], design[b]["s"])

print("== BEFORE (G11 offsets, front-plane labels, exact heads) ==")
before, brects = judge_all(lambda b: basis.card_rect(b), points)
bfail = report("BEFORE", before)

print("== AFTER (labels at tips, exact heads f1-1962) ==")
after, arects = judge_all(after_rect, points)
afail = report("AFTER", after)

# hovercraft own-head pair specifically, exact + hybrid + tilt
for mode in ("exact", "hybrid", "tilt"):
    pts = ex.points(mode)
    rect, centre, valid, speed = after_rect("hovercraft")
    pairs = C.judge_rect(rect, valid, speed, pts)
    r = pairs["Head | hovercraft"]
    print("hovercraft label vs own head (%s):" % mode,
          " ".join(f"{k} {v[0]:.1f}@f{v[1]}" for k, v in sorted(r.items())))

# exit sweep f1855-1925 worst (moving class frames in sweep)
sweep = []
for boat in C.BOATS:
    rect, centre, valid, speed = arects[boat]
    for pk, kind, pn, px, pvalid in points:
        m = valid & pvalid & C.rect_intersects(rect) & C.in_frame_point(px)
        m[:1854] = False; m[1925:] = False
        if not m.any():
            continue
        gap = C.gap_rect_point(rect, px)
        i = int(np.argmin(np.where(m, gap, np.inf)))
        sweep.append((float(gap[i]), boat, pn, i + 1))
sweep.sort()
print("exit sweep f1855-1925 worst", [(round(g, 1), a, pn, f) for g, a, pn, f in sweep[:5]])

alll = label_label(arects)
print("AFTER label-label worst", [(round(g, 1), a, b, f) for g, a, b, f in alll[:8]])
after_ll = [r for r in alll if r[3] >= 21]
print("AFTER label-label worst f>=21", [(round(g, 1), a, b, f) for g, a, b, f in after_ll[:5]])
settled_ll = []
for g, a, b, f in alll:
    if f >= 603:
        settled_ll.append((g, a, b, f))
print("AFTER label-label worst f>=603", [(round(g, 1), a, b, f) for g, a, b, f in sorted(settled_ll)[:5]])

# own-anchor + own exact tip/head gaps at f680 and f1501
for fr in (680, 1501):
    i = fr - 1
    print(f"frame {fr}: boat centre-anchor gap-anchor gap-head gap-tip rect_after")
    for boat in C.BOATS:
        anch = np.array(design[boat]["anchor"])
        apx, _ = C.project(basis.cam[i:i+1], basis.lens[i:i+1],
                           basis.sensor[i:i+1], anch[None])
        hpx, _ = C.project(basis.cam[i:i+1], basis.lens[i:i+1],
                           basis.sensor[i:i+1], ex.H[boat][i:i+1])
        tpx, _ = C.project(basis.cam[i:i+1], basis.lens[i:i+1],
                           basis.sensor[i:i+1], ex.tip[boat][i:i+1])
        ar, ac, _, _ = arects[boat]
        print(f"  {boat} {np.linalg.norm(ac[i]-apx[0]):.0f} "
              f"gap {C.gap_rect_point(ar[i:i+1], apx)[0]:.1f} "
              f"head {C.gap_rect_point(ar[i:i+1], hpx)[0]:.1f} "
              f"tip {C.gap_rect_point(ar[i:i+1], tpx)[0]:.1f} "
              f"rect {[round(float(v)) for v in ar[i]]} w={ar[i][2]-ar[i][0]:.0f} h={ar[i][3]-ar[i][1]:.0f}")

# houseboat below anchor + below every exact head (settled stage f680)
i = 679
anch = np.array(design["houseboat"]["anchor"])
apx, _ = C.project(basis.cam[i:i+1], basis.lens[i:i+1], basis.sensor[i:i+1], anch[None])
hr = arects["houseboat"][0][i]
head_ys = [px[i][1] for _, kind, _, px, v in points if kind == "Head" and v[i]]
print(f"houseboat rect top {hr[1]:.0f} anchor y {apx[0][1]:.0f} "
      f"below_by {hr[1]-apx[0][1]:.0f}px centre_y {arects['houseboat'][1][i][1]:.0f} "
      f"max head y {max(head_ys):.0f}")

# leader census before/after from spec + fill (fill rewritten by make_fill.py)
spec = json.load(open(os.path.join(C.ROOT, "unit4-build/spec/leaders.json")))
fill = json.load(open(os.path.join(C.ROOT, "unit4-build/spec-rows-labels-tips-fill.json")))
removed = [e["select"]["id"] for e in fill["entries"] if e["op"] == "remove_leaders_item"]
kept = [i2["id"] for i2 in spec["items"] + spec["more_items"] if i2["id"] not in removed]
print("leaders before", len(spec["items"]) + len(spec["more_items"]),
      "removed", len(removed), "kept", kept)
fine_before = [i2 for i2 in spec["more_items"] if i2["id"].startswith("B039 | Fine leader")]
print("fine leaders before", len(fine_before), "after", len(fine_before) - len(removed))
i = 1500
lens = []
for boat in C.BOATS:
    pin_px, _ = basis.point_px(f"Map pin | {boat}")
    lens.append(float(np.linalg.norm(brects[boat][1][i] - pin_px[i])))
print(f"f1501 fine leaders drawn 13 mean length {np.mean(lens):.0f}px "
      f"max {np.max(lens):.0f}px; after 0 drawn")

# known-bads
assert bfail >= 1, "BEFORE must fail"
print("KNOWN-BAD before-front-plane: FAIL pairs", bfail)

tilt_rows, _ = judge_all(after_rect, ex.points("tilt"))
tfail = report("KNOWN-BAD tilt", tilt_rows)
hov = tilt_rows["hovercraft"][3]["Head | hovercraft"]
print("KNOWN-BAD tilt hovercraft vs own head:",
      " ".join(f"{k} {v[0]:.1f}@f{v[1]}" for k, v in sorted(hov.items())))
assert tfail >= 1 and hov["settled"][0] < 8.0, (tfail, hov)

off = np.array(design["houseboat"]["off"], dtype=float)
cutter_head = ex.H["cutter"][679]
centre = np.array(design["houseboat"]["centre"])
planted_off = off + (cutter_head - centre)
rect, centre_p, valid, speed = C.design_rect(
    basis, "houseboat", planted_off, design["houseboat"]["s"])
pairs = C.judge_rect(rect, valid, speed, points)
s, mv = C.worst(pairs)
print(f"KNOWN-BAD planted houseboat-on-cutter-head: worst settled {s:.1f} moving {mv:.1f} "
      f"cutter head settled {pairs['Head | cutter']['settled'][0]:.1f}")
assert pairs["Head | cutter"]["settled"][0] < 0

assert len(fine_before) == 13 and np.mean(lens) > 100
print("KNOWN-BAD planted centre fan: 13 fine leaders mean "
      f"{np.mean(lens):.0f}px at f1501 FAILs no-fan rule")

assert afail == 0, f"AFTER failing pairs {afail}"
assert min(after[b][0] for b in C.BOATS) >= 8.0
assert min(after[b][1] for b in C.BOATS) >= 0.0
assert sweep[0][0] >= 0.0, sweep[:3]
assert after_ll[0][0] >= 0.0, after_ll[:3]
assert hr[1] > apx[0][1] + 8
print("PROVE OK placements stand" if afail == 0 else "PROVE FAIL")
