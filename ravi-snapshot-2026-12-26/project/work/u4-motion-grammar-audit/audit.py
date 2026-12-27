#!/usr/bin/env python3
"""Unit 4 motion-grammar audit (read-only prep).

Rules (section_zero_standards motion physics, film-wide): sensible
physical origin per asset; grow from a ~3% dot to full size at the
apex; true ballistic arcs (~16 frames); keep the bounces.

Every entrance in the Unit 4 dump is measured: an entrance is a
not-drawn -> drawn transition after frame 1 (drawn = pres>0, finite
basis > 1e-3). Per entrance: start basis ratio vs settled (median of
the last 30 drawn frames in the 90-frame window), frames to full
size (>=99% settled), origin (start position), travel to the
full-size position, arc deviation (max distance from the straight
chord, absolute and per travel), apex frame (max deviation) vs
full-size frame, bounce flags (basis overshoot >1.01, post-full dip
<0.98, post-full z range >0.01 u). Verdicts: GROW-ARC, GROW-SLIDE
(grows but straight), GROW-IN-PLACE, PARTIAL-GROW (start ratio
0.2-0.9), POP-IN-PLACE (full-size reveal; locked Unit 3 has these,
e.g. grid lines), POP-SLIDE (full size and travels straight; locked
Unit 3 has none), SHORT (span too short to judge), NONFINITE.
Census: every dump key is a judged object (>=1 entrance) or named
unjudged (never drawn / drawn from frame 1 with no entrance).
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad  plants + locked Unit 3 reference distribution
  audit.py --u4         census + entrances.csv
"""
import argparse, csv, json, os, sys
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
WINDOW = 90

def load_dump(dumpdir, stem):
    meta = json.load(open(os.path.join(dumpdir, stem + ".json")))
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(dumpdir, stem + ".mw.f32"), dtype="<f4",
                   mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dumpdir, stem + ".pres.u8"), dtype="u1",
                     mode="r").reshape(nf, nk)
    return meta, mw, pres

def drawn_basis(mw, pres):
    nf, nk = pres.shape
    drawn = np.zeros((nf, nk), bool); basis = np.zeros((nf, nk))
    nonfinite = np.zeros(nk, int)
    for k in range(nk):
        m = np.asarray(mw[:, k], dtype=np.float64)
        b = np.linalg.norm(m[:, :, :3], axis=1).max(axis=1)
        basis[:, k] = b
        present = np.asarray(pres[:, k]) > 0
        nonfinite[k] = int((present & ~np.isfinite(b)).sum())
        drawn[:, k] = present & np.isfinite(b) & (b > 1e-3)
    return drawn, basis, nonfinite

def classify(keys, drawn, basis, pos_of):
    """Entrance events from behaviour only (names never classify)."""
    events = []
    starts = np.zeros_like(drawn); starts[1:] = drawn[1:] & ~drawn[:-1]
    for k, name in enumerate(keys):
        for s in np.where(starts[:, k])[0]:
            e = min(s + WINDOW, len(drawn))
            seg = np.where(drawn[s:e, k])[0]
            ev = {"name": name, "start": int(s + 1), "span": int(len(seg))}
            if len(seg) < 6:
                ev["verdict"] = "SHORT"; events.append(ev); continue
            settled = float(np.median(basis[s:e, k][seg][-30:]))
            if not np.isfinite(settled) or settled <= 1e-3:
                ev["verdict"] = "NONFINITE"; events.append(ev); continue
            rr = basis[s:e, k] / settled
            if not np.isfinite(rr[seg]).all():
                ev["verdict"] = "NONFINITE"; events.append(ev); continue
            full = np.where(rr >= 0.99)[0]
            tf = int(full[0]) if len(full) else int(seg[-1])
            pos = pos_of(k, s, e)
            # full-size entrances (tf=0) travel after appearing: measure
            # to the last moving frame; growing entrances land at tf.
            steps = np.linalg.norm(np.diff(pos, axis=0), axis=1)
            moving = np.where(steps > 1e-4)[0]
            mend = int(moving[moving < 24].max()) + 1 if (moving < 24).any() else tf
            end_idx = tf if tf > 2 else mend
            end = pos[min(end_idx, len(pos) - 1)]
            travel = float(np.linalg.norm(end - pos[0]))
            dev, apex = 0.0, 0
            if end_idx > 2 and travel > 0.05:
                t = np.linspace(0, 1, end_idx + 1)[:, None]
                chord = pos[0] + t * (end - pos[0])
                devs = np.linalg.norm(pos[:end_idx + 1] - chord, axis=1)
                dev, apex = float(devs.max()), int(devs.argmax())
            post = rr[tf:tf + 40]
            zp = pos[tf:tf + 40, 2] if len(pos) > tf else np.zeros(1)
            ev.update(ratio=float(basis[s, k] / settled), tf=tf,
                      origin=[float(x) for x in pos[0]],
                      travel=travel, dev=dev,
                      dev_rel=dev / travel if travel > 0 else 0.0,
                      apex=apex, apex_ratio=float(rr[min(apex, len(rr)-1)]),
                      overshoot=float(post.max()) if len(post) else 1.0,
                      dip=float(post[3:].min()) if len(post) > 3 else 1.0,
                      zrange=float(zp.max() - zp.min()) if len(zp) else 0.0)
            ev["verdict"] = judge(ev)
            events.append(ev)
    return events

def judge(ev):
    ratio, travel = ev["ratio"], ev["travel"]
    arc = ev["dev"] >= 0.005 and ev["dev_rel"] >= 0.04
    if ratio <= 0.2 and travel > 0.05:
        return "GROW-ARC" if arc else "GROW-SLIDE"
    if ratio <= 0.2:
        return "GROW-IN-PLACE"
    if ratio > 0.9 and travel > 0.05:
        return "POP-SLIDE"
    if ratio > 0.9:
        return "POP-IN-PLACE"
    return "PARTIAL-GROW"

def bounce(ev):
    return (ev.get("overshoot", 1) > 1.01 or ev.get("dip", 1) < 0.98
            or ev.get("zrange", 0) > 0.01)

def census(dumpdir, stem):
    meta, mw, pres = load_dump(dumpdir, stem)
    drawn, basis, nonfinite = drawn_basis(mw, pres)
    pos_of = lambda k, s, e: np.asarray(mw[s:e, k], dtype=np.float64)[:, :, 3]
    events = classify(meta["keys"], drawn, basis, pos_of)
    judged = {ev["name"] for ev in events}
    never = [n for i, n in enumerate(meta["keys"]) if not drawn[:, i].any()]
    from_f1 = [n for i, n in enumerate(meta["keys"])
               if drawn[:, i].any() and n not in judged]
    return meta, events, judged, never, from_f1, nonfinite

def synthetic(kind):
    nf = 90
    drawn = np.zeros((nf, 1), bool); drawn[10:, 0] = True
    basis = np.ones((nf, 1)); pos = np.zeros((nf, 3))
    t = np.arange(nf)
    if kind == "slide":            # full size, straight travel
        pos[:, 0] = np.clip((t - 10) / 16, 0, 1)
    elif kind == "pop":            # full size in place
        pass
    elif kind == "grow-straight":  # dot grow, straight, no bounce
        basis[:, 0] = np.clip((t - 9) / 16, 0.03, 1)
        pos[:, 0] = np.clip((t - 10) / 16, 0, 1)
    elif kind == "grow-arc-bounce":
        basis[:, 0] = np.clip((t - 9) / 16, 0.03, 1)
        u = np.clip((t - 10) / 16, 0, 1)
        pos[:, 0] = u; pos[:, 2] = 0.25 * 4 * u * (1 - u)
        basis[27:30, 0] = 1.03; basis[30:33, 0] = 0.97  # bounce settle
    elif kind == "nan":
        basis[12, 0] = np.nan
    return drawn, basis, pos

def known_bad():
    ok = True
    expect = {"slide": "POP-SLIDE", "pop": "POP-IN-PLACE",
              "grow-straight": "GROW-SLIDE", "grow-arc-bounce": "GROW-ARC",
              "nan": "NONFINITE"}
    for kind, want in expect.items():
        drawn, basis, pos = synthetic(kind)
        # unseen-spelling names classify by behaviour, never by name
        ev = classify(["plant | " + kind.upper() + ".001#2"], drawn, basis,
                      lambda k, s, e: pos[s:e])[0]
        got = ev["verdict"]
        print("plant %-16s verdict %s bounce %s" % (kind, got, bounce(ev)))
        ok &= got == want
        if kind == "grow-straight":
            ok &= not bounce(ev); print("plant grow-straight NO-BOUNCE flagged")
        if kind == "grow-arc-bounce":
            ok &= bounce(ev)
    meta, events, judged, never, from_f1, nf_ = census(
        os.path.join(PROJ, "unit3-build/dump-gen"), "gen")
    from collections import Counter
    c = Counter(ev["verdict"] for ev in events)
    print("reference unit3 c01 keys %d events %d verdicts %s"
          % (len(meta["keys"]), len(events), dict(sorted(c.items()))))
    print("reference POP-SLIDE %d (axis/notch assembly slide is locked precedent)"
          % c["POP-SLIDE"])
    grow = [ev for ev in events if ev["verdict"].startswith("GROW")]
    print("reference grow entrances %d bounce-flagged %d tf median %s"
          % (len(grow), sum(bounce(ev) for ev in grow),
             float(np.median([ev["tf"] for ev in grow]))))
    arc = [ev for ev in events if ev["verdict"] == "GROW-ARC"]
    print("reference grow-arc %d apex-ratio median %.3f tf median %s"
          % (len(arc), float(np.median([ev["apex_ratio"] for ev in arc])),
             float(np.median([ev["tf"] for ev in arc]))))
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1

def run_u4():
    from collections import Counter
    meta, events, judged, never, from_f1, nonfinite = census(
        os.path.join(PROJ, "unit4-build/dump"), "v3")
    c = Counter(ev["verdict"] for ev in events)
    print("census keys %d judged-objects %d never-drawn %d from-f1-no-entrance %d sum %d"
          % (len(meta["keys"]), len(judged), len(never), len(from_f1),
             len(judged) + len(never) + len(from_f1)))
    print("named-unjudged %d" % (len(never) + len(from_f1)))
    print("events %d verdicts %s" % (len(events), dict(sorted(c.items()))))
    grow = [ev for ev in events if ev["verdict"].startswith("GROW")]
    print("grow entrances %d bounce-flagged %d no-bounce %d tf median %s tf max %d"
          % (len(grow), sum(bounce(ev) for ev in grow),
             sum(not bounce(ev) for ev in grow),
             float(np.median([ev["tf"] for ev in grow])),
             max(ev["tf"] for ev in grow)))
    arc = [ev for ev in events if ev["verdict"] == "GROW-ARC"]
    print("grow-arc %d apex-at-full %d apex-before-full %d apex-ratio median %.3f"
          % (len(arc), sum(ev["apex"] >= ev["tf"] - 2 for ev in arc),
             sum(ev["apex"] < ev["tf"] - 2 for ev in arc),
             float(np.median([ev["apex_ratio"] for ev in arc]))))
    for verdict in ("POP-SLIDE", "PARTIAL-GROW", "GROW-SLIDE"):
        rows = [ev for ev in events if ev["verdict"] == verdict]
        starts = Counter(ev["start"] for ev in rows)
        print("%s %d start-frames %s" % (verdict, len(rows),
              sorted(starts.items())[:12]))
        for ev in rows[:14]:
            print("  %s f%d ratio %.3f tf %d travel %.3f dev %.3f"
                  % (ev["name"], ev["start"], ev["ratio"], ev["tf"],
                     ev["travel"], ev["dev"]))
    slow = [ev for ev in grow if ev["tf"] > 30]
    print("grow tf>30 %d" % len(slow))
    for ev in slow[:14]:
        print("  slow %s f%d tf %d ratio %.3f" % (ev["name"], ev["start"],
                                                  ev["tf"], ev["ratio"]))
    print("nonfinite present frames total %d" % int(nonfinite.sum()))
    with open(os.path.join(OUT, "entrances.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["name", "start", "verdict", "ratio", "tf", "travel",
                    "dev", "dev_rel", "apex", "overshoot", "dip", "zrange",
                    "bounce", "origin_x", "origin_y", "origin_z"])
        for ev in events:
            if "ratio" not in ev:
                w.writerow([ev["name"], ev["start"], ev["verdict"]] + [""] * 13)
            else:
                w.writerow([ev["name"], ev["start"], ev["verdict"],
                            "%.4f" % ev["ratio"], ev["tf"],
                            "%.4f" % ev["travel"], "%.4f" % ev["dev"],
                            "%.4f" % ev["dev_rel"], ev["apex"],
                            "%.4f" % ev["overshoot"], "%.4f" % ev["dip"],
                            "%.4f" % ev["zrange"], bounce(ev)] +
                           ["%.3f" % x for x in ev["origin"]])
    print("entrances.csv rows %d" % len(events))
    return 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    sys.exit(known_bad() if a.known_bad else run_u4())
