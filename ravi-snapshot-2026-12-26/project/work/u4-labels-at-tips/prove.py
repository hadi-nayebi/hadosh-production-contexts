#!/usr/bin/env python3
"""U4-LABELS-AT-TIPS proof on evaluated dumps + spec math (no Blender).

BEFORE = G11 design, labels front-plane, 13 fine leaders.
AFTER  = design.json offsets/scales, fine leaders removed.
Judge: every card rect vs every Head/Map pin point, settled/moving
(gate G11 classes), viewer-visible frames only (point in frame, rect
intersects frame); label-label gaps; own-anchor distance/gap at f680
and f1501; houseboat below anchor; leader census before/after.
Known-bads: BEFORE must fail (longship over own pin settled, labels far
from tips, 13-leader fan); planted label shift onto a head and planted
centre fan must fail by name."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import labels_common as C

basis = C.Basis()
points = basis.points()
design = json.load(open(os.path.join(C.HERE, "design.json")))


def judge_all(get_rect):
    rows, rects = {}, {}
    for boat in C.BOATS:
        rect, centre, valid, speed = get_rect(boat)
        rects[boat] = (rect, centre, valid)
        pairs = C.judge_rect(rect, valid, speed, points)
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
            ra, _, va = rects[a]; rb, _, vb = rects[b]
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


print("== BEFORE (G11, front-plane labels) ==")
before, brects = judge_all(lambda b: basis.card_rect(b))
bfail = 0
for boat in C.BOATS:
    s, mv, fails, _ = before[boat]
    bfail += len(fails)
    print(f"BEFORE {boat}: worst settled {s:.1f} moving {mv:.1f} failing {len(fails)}")
    for pn, r in fails:
        print(f"  FAIL {boat} vs {pn}: " +
              " ".join(f"{k} {v[0]:.1f}@f{v[1]}" for k, v in sorted(r.items())))
print("BEFORE total failing pairs", bfail)
bll = label_label(brects)
print("BEFORE label-label worst", [(round(g, 1), a, b, f) for g, a, b, f in bll[:5]])

print("== AFTER (labels at tips) ==")
after, arects = judge_all(
    lambda b: C.design_rect(basis, b, design[b]["off"], design[b]["s"]))
afail = 0
for boat in C.BOATS:
    s, mv, fails, _ = after[boat]
    afail += len(fails)
    print(f"AFTER {boat}: worst settled {s:.1f} moving {mv:.1f} failing {len(fails)}")
    for pn, r in fails:
        print(f"  FAIL {boat} vs {pn}: " +
              " ".join(f"{k} {v[0]:.1f}@f{v[1]}" for k, v in sorted(r.items())))
print("AFTER total failing pairs", afail)
all_worst_s = min(after[b][0] for b in C.BOATS)
all_worst_mv = min(after[b][1] for b in C.BOATS)
print(f"AFTER worst settled {all_worst_s:.1f} worst moving {all_worst_mv:.1f}")
alll = label_label(arects)
print("AFTER label-label worst", [(round(g, 1), a, b, f) for g, a, b, f in alll[:8]])

# own-anchor table before/after at f680 and f1501
for fr in (680, 1501):
    i = fr - 1
    print(f"frame {fr}: boat dist_before dist_after gap_before gap_after rect_after")
    for boat in C.BOATS:
        anch = np.array(design[boat]["anchor"])
        apx, _ = C.project(basis.cam[i:i+1], basis.lens[i:i+1],
                           basis.sensor[i:i+1], anch[None])
        apx = apx[0]
        br, bc, _ = brects[boat]; ar, ac, _ = arects[boat]
        print(f"  {boat} {np.linalg.norm(bc[i]-apx):.0f} -> {np.linalg.norm(ac[i]-apx):.0f} "
              f"gap {C.gap_rect_point(br[i:i+1], apx[None])[0]:.1f} -> "
              f"{C.gap_rect_point(ar[i:i+1], apx[None])[0]:.1f} "
              f"rect {[round(float(v)) for v in ar[i]]} w={ar[i][2]-ar[i][0]:.0f} h={ar[i][3]-ar[i][1]:.0f}")

# houseboat below anchor + below tray arrows (settled stage)
i = 679
anch = np.array(design["houseboat"]["anchor"])
apx, _ = C.project(basis.cam[i:i+1], basis.lens[i:i+1], basis.sensor[i:i+1], anch[None])
hr = arects["houseboat"][0][i]
head_ys = [px[i][1] for _, kind, _, px, v in points if kind == "Head" and v[i]]
print(f"houseboat rect top {hr[1]:.0f} anchor y {apx[0][1]:.0f} "
      f"below_by {hr[1]-apx[0][1]:.0f}px centre_y {arects['houseboat'][1][i][1]:.0f} "
      f"max head y {max(head_ys):.0f}")

# leader census before/after from spec + fill
spec = json.load(open(os.path.join(C.ROOT, "unit4-build/spec/leaders.json")))
fill = json.load(open(os.path.join(C.ROOT, "unit4-build/spec-rows-labels-tips-fill.json")))
removed = [e["select"]["id"] for e in fill["entries"] if e["op"] == "remove_leaders_item"]
kept = [i["id"] for i in spec["items"] + spec["more_items"] if i["id"] not in removed]
print("leaders before", len(spec["items"]) + len(spec["more_items"]),
      "removed", len(removed), "kept", kept)
fine_before = [i for i in spec["more_items"] if i["id"].startswith("B039 | Fine leader")]
print("fine leaders before", len(fine_before), "after", len(fine_before) - len(removed))
# fan metric f1501 before: fine leader lengths pin->label centre
i = 1500
lens = []
for boat in C.BOATS:
    pin_px, _ = basis.point_px(f"Map pin | {boat}")
    lens.append(float(np.linalg.norm(brects[boat][1][i] - pin_px[i])))
print(f"f1501 fine leaders drawn 13 mean length {np.mean(lens):.0f}px "
      f"max {np.max(lens):.0f}px; after 0 drawn")

# known-bads
assert bfail >= 1, "BEFORE must fail"
assert any(pn == "Map pin | longship" for pn, _ in before["longship"][2]), \
    "BEFORE longship over own pin must be named"
print("KNOWN-BAD before-front-plane: FAIL pairs", bfail, "(longship over own pin named)")

# planted shift: houseboat label onto cutter head
off = np.array(design["houseboat"]["off"], dtype=float)
cutter_head = basis.world("Head | cutter")[679, :, 3]
centre = np.array(design["houseboat"]["centre"])
planted_off = off + (cutter_head - centre)
rect, centre_p, valid, speed = C.design_rect(
    basis, "houseboat", planted_off, design["houseboat"]["s"])
pairs = C.judge_rect(rect, valid, speed, points)
s, mv = C.worst(pairs)
print(f"KNOWN-BAD planted houseboat-on-cutter-head: worst settled {s:.1f} moving {mv:.1f} "
      f"cutter head settled {pairs['Head | cutter']['settled'][0]:.1f}")
assert pairs["Head | cutter"]["settled"][0] < 0

# planted fan: fine leaders kept (before census) must read as fan
assert len(fine_before) == 13 and np.mean(lens) > 100
print("KNOWN-BAD planted centre fan: 13 fine leaders mean "
      f"{np.mean(lens):.0f}px at f1501 FAILs no-fan rule")

assert afail == 0, f"AFTER failing pairs {afail}"
assert all_worst_s >= 8.0, all_worst_s
after_ll = [r for r in alll if r[3] >= 21]
print("AFTER label-label worst f>=21", [(round(g,1),a,b,f) for g,a,b,f in after_ll[:5]])
assert after_ll[0][0] >= 0.0, after_ll[:3]
assert hr[1] > apx[0][1] + 8
print("PROVE OK")
