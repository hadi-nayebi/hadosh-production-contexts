#!/usr/bin/env python3
"""Unit 4 exit audit (read-only prep).

Rules (section_zero_standards Exits, Hadi Dec 23 2026): exits chosen
per asset per unit (shrink, fade or other), never one unit-wide rule;
the same asset type never exits differently in nearby scenes; an exit
usually mirrors the entrance.

Every exit in the Unit 4 dump is measured: an exit is a drawn ->
not-drawn transition before the final frame (drawn = pres>0, finite
basis > 1e-3). Per exit: asset type (anchored name patterns, FONT
type = label; keyword-bearing names outside the anchored patterns are
named near-miss, never silently typed), mode from behaviour in the
drawn span (basis ratio at last drawn frame vs settled 95th-percentile
basis, object-colour alpha ratio, travel during the exit), exit
duration (last full-size/full-alpha/still frame in the WHOLE drawn
span to last drawn; NO search window -- a long assembly shrink
counts in full, so duration and beat-overrun can exceed any beat), and whether
an exit that began inside a beat finishes after that beat ends
(beat onsets unit4-ravi-v2/work/audio/u4-v2.json v2_frame).
Modes: SHRINK, SHRINK-TRAVEL, PARTIAL-SHRINK, FADE, PARTIAL-FADE,
SLIDE-OUT, POP-OUT, SHORT, NONFINITE. Consistency: same type exiting
in more than one mode within any 90-frame (3 s) window is a
MIXED-NEARBY cluster. Census: every dump key is a judged object
(>=1 exit) or named unjudged (never drawn / drawn to the final frame
with no exit). Known-bad plants go through classify()+judge() together.
  audit.py --known-bad  plants + locked Unit 3 reference distribution
  audit.py --u4         census + exits.csv
"""
import argparse, csv, json, os, re, sys
import numpy as np
from collections import Counter, defaultdict

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
NEARBY = 90

TYPE_PATTERNS = [
    ("label", r"^(Ink|B\d{3} \| Ink) \| .+$"),
    ("card", r"^(Clear plate|Rim|Glaze) \| .+$"),
    ("leader", r"^(Leader|Leader thread|Fine leader|B\d{3} \| Fine leader|Thread|Tether)( \| .+)?$"),
    ("boat-shape", r"^(Fleet|Model) \| .+$"),
    ("arrow", r"^(Vector|Shaft|Arrowhead|Indicator|Highlight)(\.\d+)?( \| .+)?$"),
    ("arrow", r"^B\d{3} \| (Speed|Size|History|Time) (axis|arrowhead|heading)( .+)?$"),
    ("arrow", r"^B\d{3} \| Highlight(\.\d+)?$"),
    ("arrow", r"^(Speed|Size|History|Time) axis$"),
    ("grid", r"^(B\d{3} \| )?(Parallel|Drop|Major axis|Principal measure|Size division|History division|Speed division|Grid|Plumb)(\.\d+)?( .+| \| .+)?$"),
    ("register", r"^(Register|B\d{3} \| Register|Readout|B\d{3} \| Readout)(\.\d+)?( .+| \| .+)?$"),
    ("card", r"^Photo \| (rim|paper|Full frame)$"),
]
KEYWORDS = ("ink", "clear plate", "rim", "glaze", "leader", "thread",
            "fleet", "model", "vector", "shaft", "arrowhead",
            "indicator", "parallel", "division", "register")

def classify_type(name, obj_type=""):
    if obj_type == "FONT":
        return "label"
    for typ, pat in TYPE_PATTERNS:
        if re.match(pat, name, re.IGNORECASE):
            return typ
    low = name.lower()
    if any(k in low for k in KEYWORDS):
        return "near-miss"
    return "other"

def load_dump(dumpdir, stem):
    meta = json.load(open(os.path.join(dumpdir, stem + ".json")))
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(dumpdir, stem + ".mw.f32"), dtype="<f4",
                   mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dumpdir, stem + ".pres.u8"), dtype="u1",
                     mode="r").reshape(nf, nk)
    col = np.memmap(os.path.join(dumpdir, stem + ".col.f32"), dtype="<f4",
                    mode="r").reshape(nf, nk, 4)
    return meta, mw, pres, col

def drawn_basis_alpha(mw, pres, col):
    nf, nk = pres.shape
    drawn = np.zeros((nf, nk), bool); basis = np.zeros((nf, nk))
    alpha = np.asarray(col[:, :, 3], dtype=np.float64)
    nonfinite = np.zeros(nk, int)
    for k in range(nk):
        m = np.asarray(mw[:, k], dtype=np.float64)
        b = np.linalg.norm(m[:, :, :3], axis=1).max(axis=1)
        basis[:, k] = b
        present = np.asarray(pres[:, k]) > 0
        nonfinite[k] = int((present & ~np.isfinite(b)).sum())
        drawn[:, k] = present & np.isfinite(b) & (b > 1e-3)
    return drawn, basis, alpha, nonfinite

def judge(ev):
    if ev["verdict"] in ("SHORT", "NONFINITE"):
        return ev["verdict"]
    r, a, travel = ev["ratio_end"], ev["alpha_end"], ev["travel"]
    if not all(np.isfinite([r, a, travel])):
        return "NONFINITE"
    if a <= 0.2 and r > 0.9:
        return "FADE"
    if a < 0.9 and r > 0.9:
        return "PARTIAL-FADE"
    if r <= 0.2:
        return "SHRINK-TRAVEL" if travel > 0.05 else "SHRINK"
    if r <= 0.9:
        return "PARTIAL-SHRINK"
    return "SLIDE-OUT" if travel > 0.05 else "POP-OUT"

def classify(keys, types, drawn, basis, alpha, pos_of):
    """Exit events: type by anchored pattern, mode by behaviour."""
    events = []
    nf = len(drawn)
    for k, name in enumerate(keys):
        d = drawn[:, k]
        ends = np.where(d[:-1] & ~d[1:])[0]
        for e in ends:
            s = e
            while s > 0 and d[s - 1]:
                s -= 1
            span = e - s + 1
            ev = {"name": name, "type": classify_type(name, types.get(name, "")),
                  "start": int(s + 1), "last": int(e + 1), "span": int(span)}
            if span < 6:
                ev["verdict"] = "SHORT"; events.append(ev); continue
            seg_b = basis[s:e + 1, k]; seg_a = alpha[s:e + 1, k]
            if not (np.isfinite(seg_b).all() and np.isfinite(seg_a).all()):
                ev["verdict"] = "NONFINITE"; events.append(ev); continue
            settled = float(np.percentile(seg_b, 95))
            a_settled = float(np.percentile(seg_a, 95))
            if settled <= 1e-3:
                ev["verdict"] = "NONFINITE"; events.append(ev); continue
            rr = seg_b / settled
            aa = seg_a / a_settled if a_settled > 1e-3 else np.ones_like(seg_a)
            pos = pos_of(k, s, e + 1)
            # exit start: last full-size, full-alpha, still frame in
            # the WHOLE drawn span (no window; round 1 capped the
            # search at the last 90 frames, understating long exits)
            steps = np.linalg.norm(np.diff(pos, axis=0), axis=1)
            still = np.ones(span, bool); still[:-1] = steps <= 1e-4; still[-1] = still[-2]
            full = np.where((rr >= 0.99) & (aa >= 0.99) & still)[0]
            xstart = int(full[-1]) if len(full) else 0
            ev.update(ratio_end=float(rr[-1]), alpha_end=float(aa[-1]),
                      duration=int(span - 1 - xstart),
                      exit_start=int(s + xstart + 1),
                      travel=float(np.linalg.norm(pos[-1] - pos[xstart])),
                      verdict="")
            ev["verdict"] = judge(ev)
            events.append(ev)
    return events

def mixed_nearby(events):
    """Same type, >1 mode, exits whose last frames lie within NEARBY."""
    by_type = defaultdict(list)
    for ev in events:
        if ev["type"] in ("other", "near-miss") or ev["verdict"] in ("SHORT", "NONFINITE"):
            continue
        by_type[ev["type"]].append(ev)
    clusters = []
    for typ, evs in sorted(by_type.items()):
        evs.sort(key=lambda e: e["last"])
        i = 0
        while i < len(evs):
            j = i
            while j + 1 < len(evs) and evs[j + 1]["last"] - evs[i]["last"] <= NEARBY:
                j += 1
            fam = {"SHRINK": "shrink", "SHRINK-TRAVEL": "shrink",
                   "PARTIAL-SHRINK": "shrink", "FADE": "fade",
                   "PARTIAL-FADE": "fade", "POP-OUT": "pop",
                   "SLIDE-OUT": "slide"}
            modes = Counter(fam[e["verdict"]] for e in evs[i:j + 1])
            if len(modes) > 1:
                clusters.append((typ, evs[i]["last"], evs[j]["last"], dict(modes)))
                i = j + 1
            else:
                i += 1
    return clusters

def beat_overruns(events, onsets):
    """Exit began inside a beat, last drawn frame at/after next onset."""
    out = []
    bounds = sorted(onsets.items(), key=lambda kv: kv[1])
    for ev in events:
        if "exit_start" not in ev:
            continue
        for (beat, f0), (_, f1) in zip(bounds, bounds[1:]):
            if f0 <= ev["exit_start"] < f1 and ev["last"] >= f1:
                out.append((beat, ev))
    return out

def census(dumpdir, stem):
    meta, mw, pres, col = load_dump(dumpdir, stem)
    drawn, basis, alpha, nonfinite = drawn_basis_alpha(mw, pres, col)
    pos_of = lambda k, s, e: np.asarray(mw[s:e, k], dtype=np.float64)[:, :, 3]
    events = classify(meta["keys"], meta.get("types", {}), drawn, basis, alpha, pos_of)
    judged = {ev["name"] for ev in events}
    never = [n for i, n in enumerate(meta["keys"]) if not drawn[:, i].any()]
    to_end = [n for i, n in enumerate(meta["keys"])
              if drawn[:, i].any() and n not in judged]
    return meta, events, judged, never, to_end, nonfinite

def synthetic(kind, name="Ink | plant"):
    if kind in ("long-shrink", "long-slide"):
        nf = 400
        drawn = np.zeros((nf, 1), bool); drawn[:300, 0] = True
        basis = np.ones((nf, 1)); alpha = np.ones((nf, 1)); pos = np.zeros((nf, 3))
        t = np.arange(nf)
        if kind == "long-shrink":
            basis[:, 0] = np.where(t < 180, 1.0,
                                   np.clip(1 - (t - 179) / 121, 0.03, 1))
        else:
            pos[:, 0] = np.clip((t - 179) / 120, 0, 1)
        return [name], {}, drawn, basis, alpha, (lambda k, s, e: pos[s:e])
    nf = 120
    drawn = np.zeros((nf, 1), bool); drawn[:60, 0] = True
    basis = np.ones((nf, 1)); alpha = np.ones((nf, 1)); pos = np.zeros((nf, 3))
    t = np.arange(nf)
    if kind == "shrink":
        basis[:, 0] = np.clip((60 - t) / 16, 0.03, 1)
    elif kind == "fade":
        alpha[:, 0] = np.clip((60 - t) / 16, 0.03, 1)
    elif kind == "pop":
        pass
    elif kind == "slide":
        pos[:, 0] = np.clip((t - 44) / 16, 0, 1)
    elif kind == "nan":
        basis[50, 0] = np.nan
    return [name], {}, drawn, basis, alpha, (lambda k, s, e: pos[s:e])

def known_bad():
    ok = True
    expect = {"shrink": "SHRINK", "fade": "FADE", "pop": "POP-OUT",
              "slide": "SLIDE-OUT", "nan": "NONFINITE"}
    for kind, want in expect.items():
        ev = classify(*synthetic(kind))[0]
        print("plant %-8s type %s verdict %s duration %s"
              % (kind, ev["type"], ev["verdict"], ev.get("duration")))
        ok &= ev["verdict"] == want and ev["type"] == "label"
    # unseen spellings: case-insensitive anchored match types, keyword
    # outside the anchored pattern is near-miss named, never typed
    for name, want in [("INK | WORD", "label"), ("Vector | canoe", "arrow"),
                       ("ink|word.001#2", "near-miss"),
                       ("Fleet | Speedboats", "boat-shape"),
                       ("speed_boat hull", "other")]:
        got = classify_type(name)
        print("plant name %-18s type %s" % (name, got)); ok &= got == want
    # same type, different mode nearby -> MIXED-NEARBY flagged
    evs = []
    for kind, shift in (("shrink", 0), ("fade", 10)):
        keys, types, drawn, basis, alpha, pos_of = synthetic(kind)
        drawn = np.roll(drawn, shift, axis=0); basis = np.roll(basis, shift, axis=0)
        alpha = np.roll(alpha, shift, axis=0)
        evs += classify(keys, types, drawn, basis, alpha, pos_of)
    cl = mixed_nearby(evs)
    print("plant same-type shrink+fade nearby clusters %s" % (cl,))
    ok &= len(cl) == 1
    # exit beginning inside a beat, ending after it -> OVERRUN flagged;
    # exit finishing inside its beat is clear
    keys, types, drawn, basis, alpha, pos_of = synthetic("shrink")
    ev = classify(keys, types, drawn, basis, alpha, pos_of)[0]
    over = beat_overruns([ev], {"B1": 1, "B2": 55, "B3": 119})
    clear = beat_overruns([ev], {"B1": 1, "B2": 90, "B3": 119})
    print("plant beat-overrun exit_start %d last %d over %d clear %d"
          % (ev["exit_start"], ev["last"], len(over), len(clear)))
    ok &= len(over) == 1 and len(clear) == 0
    # >90-frame exits: duration measured uncapped, overrun by name
    for kind, want in (("long-shrink", "SHRINK"), ("long-slide", "SLIDE-OUT")):
        ev = classify(*synthetic(kind))[0]
        over = beat_overruns([ev], {"B1": 1, "B2": 250, "B3": 399})
        print("plant %-12s verdict %s exit_start %d last %d duration %d over %d"
              % (kind, ev["verdict"], ev["exit_start"], ev["last"],
                 ev["duration"], len(over)))
        ok &= ev["verdict"] == want and ev["duration"] > 90 and len(over) == 1
    print("long plants exceed 90 frames uncapped")
    print("plant judge-nan verdict %s" % judge(
        {"verdict": "", "ratio_end": float("nan"), "alpha_end": 1.0,
         "travel": 0.0}))
    ok &= judge({"verdict": "", "ratio_end": float("nan"),
                 "alpha_end": 1.0, "travel": 0.0}) == "NONFINITE"
    meta, events, judged, never, to_end, nf_ = census(
        os.path.join(PROJ, "unit3-build/dump-gen"), "gen")
    c = Counter(ev["verdict"] for ev in events)
    print("reference unit3 c01 keys %d events %d verdicts %s"
          % (len(meta["keys"]), len(events), dict(sorted(c.items()))))
    print("reference types %s" % dict(sorted(Counter(
        ev["type"] for ev in events).items())))
    cl = mixed_nearby(events)
    print("reference mixed-nearby clusters %d %s" % (len(cl), cl[:8]))
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1

def run_u4():
    meta, events, judged, never, to_end, nonfinite = census(
        os.path.join(PROJ, "unit4-build/dump"), "v3")
    c = Counter(ev["verdict"] for ev in events)
    print("census keys %d judged-objects %d never-drawn %d drawn-to-end-no-exit %d sum %d"
          % (len(meta["keys"]), len(judged), len(never), len(to_end),
             len(judged) + len(never) + len(to_end)))
    print("named-unjudged %d" % (len(never) + len(to_end)))
    print("events %d verdicts %s" % (len(events), dict(sorted(c.items()))))
    print("types %s" % dict(sorted(Counter(ev["type"] for ev in events).items())))
    for typ in sorted({ev["type"] for ev in events}):
        rows = [ev for ev in events if ev["type"] == typ]
        print("type %-10s events %d modes %s" % (typ, len(rows), dict(sorted(
            Counter(e["verdict"] for e in rows).items()))))
    dur = [ev["duration"] for ev in events if "duration" in ev]
    print("duration median %s max %d over-30 %d over-90 %d"
          % (float(np.median(dur)), max(dur), sum(d > 30 for d in dur),
             sum(d > 90 for d in dur)))
    for ev in sorted((e for e in events if e.get("duration", 0) > 90),
                     key=lambda e: -e["duration"]):
        print("  LONG %s type %s mode %s exit_start f%d last f%d duration %d ratio %.3f"
              % (ev["name"], ev["type"], ev["verdict"], ev["exit_start"],
                 ev["last"], ev["duration"], ev["ratio_end"]))
    cl = mixed_nearby(events)
    print("mixed-nearby clusters %d" % len(cl))
    for typ, f0, f1, modes in cl:
        print("  MIXED %s f%d-%d %s" % (typ, f0, f1, modes))
    audio = json.load(open(os.path.join(
        PROJ, "unit4-ravi-v2/work/audio/u4-v2.json")))
    onsets = {t["id"]: t["v2_frame"] for t in audio["takes"]}
    over = beat_overruns(events, onsets)
    print("beat-overrun exits %d" % len(over))
    for beat, ev in over[:20]:
        print("  OVERRUN %s %s type %s mode %s exit_start f%d last f%d"
              % (beat, ev["name"], ev["type"], ev["verdict"],
                 ev["exit_start"], ev["last"]))
    for verdict in ("POP-OUT", "SLIDE-OUT", "PARTIAL-SHRINK", "PARTIAL-FADE", "FADE"):
        rows = [ev for ev in events if ev["verdict"] == verdict]
        starts = Counter(ev["last"] for ev in rows)
        print("%s %d last-frames %s" % (verdict, len(rows),
              sorted(starts.items())[:12]))
        for ev in rows[:14]:
            print("  %s type %s last f%d ratio %.3f alpha %.3f duration %d travel %.3f"
                  % (ev["name"], ev["type"], ev["last"], ev["ratio_end"],
                     ev["alpha_end"], ev["duration"], ev["travel"]))
    with open(os.path.join(OUT, "exits.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["name", "type", "span_start", "exit_start", "last",
                    "span", "duration", "ratio_end", "alpha_end",
                    "travel", "verdict"])
        for ev in sorted(events, key=lambda e: (e["last"], e["name"])):
            w.writerow([ev["name"], ev["type"], ev["start"],
                        ev.get("exit_start", ""), ev["last"], ev["span"],
                        ev.get("duration", ""), ev.get("ratio_end", ""),
                        ev.get("alpha_end", ""), ev.get("travel", ""),
                        ev["verdict"]])
    print("exits.csv rows %d" % len(events))
    return 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    sys.exit(known_bad() if a.known_bad else run_u4())
