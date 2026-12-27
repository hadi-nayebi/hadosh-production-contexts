#!/usr/bin/env python3
"""Unit 4 naming-emphasis audit (read-only prep).

Standard (section_zero_standards, Missing animation, Hadi Dec 23 14:26):
when narration names/defines/compares something, the picture should
acknowledge it; a long still while a named thing is discussed is a gap.
Only necessary animation; question pauses / deliberate stillness quiet.

Census: every naming row of every Unit 4 beat B036-B048 (locked texts,
cut17-prep Transcript.md via u4-pause-retime-audit BEATS; beat windows
from unit4-ravi-v2/work/audio/u4-v2.json v2_frame onsets). Each row:
named thing -> anchored dump-name pattern (case-insensitive, suffix
variants enumerated), judged over unit4-build/dump v3, or named
UNJUDGED with reason (abstract thing with no dump object).
Drawn = pres>0 and max world basis norm > 1e-3 (story-order def).
Emphasis inside the beat window vs the 30 frames just before:
  APPEARS  first drawn inside window
  MOVES    position range in window > 0.02 u and > 2x pre-window range
  GROWS    basis-norm relative range in window > 5% and > 2x pre
  COLOUR   object-colour channel range in window > 0.05 and > 2x pre
Verdicts: EMPHASIS (any), STILL (drawn, none), ABSENT (none drawn in
window), UNJUDGED (named). Question beats flagged: stillness may be
deliberate, named not auto-failed.
  audit.py --known-bad  planted still naming flagged, planted emphasis
                        passes, locked Unit 3 B027 arrow naming measured
  audit.py --u4         census + naming.csv
"""
import argparse, csv, json, os, re, sys
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
PRE = 30

# beat, locked text, [(named thing, anchored pattern or None=unjudged, why)]
BEATS = [
 ("B036", "We need a third number, pointing straight up from the tray.", [
   ("third number / up direction", r"^B036 \| Speed (axis|heading|study)(#\d+)?$", ""),
   ("tray", r"^(Tray|Grid • size and history)(#\d+)?$", "")]),
 ("B037", "Let this grid mark a reference speed. The speedboat points above it. The slower houseboat points below.", [
   ("grid / reference speed", r"^B037 \| (The speed reference|Parallel.*|Suspended XY)(#\d+)?$", ""),
   ("speedboat", r"^(Vector|Shaft|Head|Word|Rim|Ink) \| (speedboat|SPEEDBOAT)(#\d+)?$", ""),
   ("houseboat", r"^(Vector|Shaft|Head|Word|Rim|Ink) \| (houseboat|HOUSEBOAT)(#\d+)?$", "")]),
 ("B038", "Watch the speedboat rise. Its mark on the tray stays put. Speed changes without touching size or history.", [
   ("speedboat", r"^(Vector|Shaft|Head|Word|Rim|Ink) \| (speedboat|SPEEDBOAT)(#\d+)?$", ""),
   ("mark on the tray", r"^Map pin \| speedboat(#\d+)?$", ""),
   ("speed", r"^(B036 \| Speed axis|Indicator \| SPEED)(#\d+)?$", ""),
   ("size", r"^(Size axis|Size division.*|Indicator \| SIZE)(#\d+)?$", ""),
   ("history", r"^(History axis|History division.*|Indicator \| HISTORY)(#\d+)?$", "")]),
 ("B039", "What would our map look like if we gave every vessel a number for speed?", [
   ("map", None, "abstract: whole tray map, no single dump object"),
   ("every vessel", r"^Vector \| [a-z]+(#\d+)?$", ""),
   ("number for speed", r"^(B036 \| Speed axis|B039 \| .*speed.*)(#\d+)?$", "")]),
 ("B040", "Let's keep a picture of this pattern, too.", [
   ("picture", r"^(B040 \| Photograph|Photo \| .*|B040 \| .*)$", ""),
   ("pattern", None, "abstract: arrow pattern, no single dump object")]),
 ("B041", "Which two arrows still point almost the same way?", [
   ("two arrows", r"^(Vector|Shaft|Head) \| (houseboat|cutter)(#\d+)?$", "")]),
 ("B042", "Look at the houseboat and the cutter.", [
   ("houseboat", r"^(Vector|Shaft|Head|Word|Rim|Ink) \| (houseboat|HOUSEBOAT)(#\d+)?$", ""),
   ("cutter", r"^(Vector|Shaft|Head|Word|Rim|Ink) \| (cutter|CUTTER)(#\d+)?$", "")]),
 ("B043", "This cutter patrols the coast. On our map, it comes close to the houseboat in size, history, and speed.", [
   ("cutter", r"^(Vector|Shaft|Head|Word|Rim|Ink) \| (cutter|CUTTER)(#\d+)?$", ""),
   ("coast", None, "no coast object in dump census names"),
   ("houseboat", r"^(Vector|Shaft|Head|Word|Rim|Ink) \| (houseboat|HOUSEBOAT)(#\d+)?$", ""),
   ("size/history/speed", r"^(Indicator \| (SIZE|HISTORY|SPEED)|Size axis|History axis|B036 \| Speed axis)(#\d+)?$", "")]),
 ("B044", "But the houseboat was designed to be a home. Where does that purpose show up?", [
   ("houseboat", r"^(Vector|Shaft|Head|Word|Rim|Ink) \| (houseboat|HOUSEBOAT)(#\d+)?$", ""),
   ("home / purpose", None, "abstract purpose; no purpose object until B045 register")]),
 ("B045", "Move it this way, and its size changes. This way changes its history. Lift it, and its speed changes.", [
   ("size", r"^(B045 \| (size|Highlight|SIZE|Size)|Indicator \| SIZE)(#\d+)?$", ""),
   ("history", r"^(B045 \| (history|Highlight\.001|HISTORY|History)|Indicator \| HISTORY)(#\d+)?$", ""),
   ("speed", r"^(B045 \| (speed|Highlight\.002|SPEED|Speed)|Indicator \| SPEED)(#\d+)?$", "")]),
 ("B046", "To give purpose a direction of its own, we'd need a fourth number.", [
   ("purpose", None, "abstract; fourth slot is the next row"),
   ("fourth number / direction", r"^(B046 \| .*|Indicator \| FOURTH)(#\d+)?$", "")]),
 ("B047", "Where could its arrow go? There's no direction left in this room that's perpendicular to all three.", [
   ("its arrow / trial direction", r"^(B047 \| Trial direction|Trial \| .*)$", ""),
   ("perpendicular / right angle", r"^(B047 \| Right angle.*|Right angle.*)$", ""),
   ("room", None, "workshop set, continuity, not a naming emphasis")]),
 ("B048", "Let's step inside the computer and look at our map another way.", [
   ("computer", r"^(Workshop \| CRT terminal and keyboard|CRT \| .*|B048 \| .*)$", ""),
   ("map", None, "abstract: whole map, phosphor projection is computer row")]),
]

def classify(pattern, keys):
    """Anchored, case-insensitive; extra members classify and are judged."""
    if pattern is None:
        return []
    rx = re.compile(pattern, re.I)
    return [k for k in keys if rx.match(k)]

def judge(metrics):
    """metrics: list of per-object dicts. Returns (verdict, kinds)."""
    if not metrics:
        return "ABSENT", []
    kinds = set()
    for m in metrics:
        if not m["drawn_in"]:
            continue
        if m["appears"]:
            kinds.add("APPEARS")
        if m["pos_in"] > 0.02 and m["pos_in"] > 2 * m["pos_pre"]:
            kinds.add("MOVES")
        if m["grow_in"] > 0.05 and m["grow_in"] > 2 * m["grow_pre"]:
            kinds.add("GROWS")
        if m["col_in"] > 0.05 and m["col_in"] > 2 * m["col_pre"]:
            kinds.add("COLOUR")
    if kinds:
        return "EMPHASIS", sorted(kinds)
    if any(m["drawn_in"] for m in metrics):
        return "STILL", []
    return "ABSENT", []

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

def metrics_for(names, keys, mw, pres, col, f0, f1, frame_off=0):
    """Window frames f0..f1 inclusive, 1-based global; dump row = f-1-frame_off."""
    out = []
    nf = pres.shape[0]
    def rows(a, b):
        a = max(a, frame_off + 1); b = min(b, frame_off + nf)
        return a - 1 - frame_off, b - frame_off  # slice bounds
    ia, ib = rows(f0, f1)
    pa, pb = rows(f0 - PRE, f0 - 1)
    for name in names:
        k = keys.index(name)
        m = np.asarray(mw[:, k], dtype=np.float64)
        basis = np.linalg.norm(m[:, :, :3], axis=1).max(axis=1)
        drawn = (np.asarray(pres[:, k]) > 0) & (basis > 1e-3)
        pos = m[:, :, 3]
        c = np.asarray(col[:, k], dtype=np.float64)
        def rng(arr, a, b, mask):
            if b <= a or not mask[a:b].any():
                return 0.0
            seg = arr[a:b][mask[a:b]]
            return float(np.ptp(seg, axis=0).max()) if seg.size else 0.0
        def grow(a, b):
            if b <= a or not drawn[a:b].any():
                return 0.0
            seg = basis[a:b][drawn[a:b]]
            return float(np.ptp(seg) / max(seg.max(), 1e-9))
        first = int(np.argmax(drawn)) + 1 + frame_off if drawn.any() else None
        out.append({
            "name": name, "drawn_in": bool(drawn[ia:ib].any()),
            "appears": bool(first is not None and f0 <= first <= f1),
            "first_drawn": first,
            "pos_in": rng(pos, ia, ib, drawn), "pos_pre": rng(pos, pa, pb, drawn),
            "grow_in": grow(ia, ib), "grow_pre": grow(pa, pb),
            "col_in": rng(c, ia, ib, drawn), "col_pre": rng(c, pa, pb, drawn)})
    return out

def known_bad():
    keys = ["Vector | planted", "Vector | mover", "Word | planted"]
    pat = r"^Vector \| (planted|mover)(#\d+)?$"
    still = [{"name": "Vector | planted", "drawn_in": True, "appears": False,
              "pos_in": 0.0, "pos_pre": 0.0, "grow_in": 0.0, "grow_pre": 0.0,
              "col_in": 0.0, "col_pre": 0.0}]
    mover = [dict(still[0], name="Vector | mover", pos_in=0.10, pos_pre=0.0)]
    absent = [dict(still[0], drawn_in=False)]
    rows = [("planted still naming", still, "STILL"),
            ("planted moving naming", mover, "EMPHASIS"),
            ("planted absent naming", absent, "ABSENT")]
    ok = classify(pat, keys) == ["Vector | planted", "Vector | mover"]
    print("classify anchored:", classify(pat, keys))
    for label, ms, want in rows:
        verdict, kinds = judge(ms)
        print("%s: %s %s (want %s)" % (label, verdict, kinds, want))
        ok &= verdict == want
    # locked Unit 3 reference: B027 "Now draw an arrow..." f1334, C3 dump
    meta, mw, pres, col = load_dump(os.path.join(PROJ, "unit3-build/dump-gen-c03"), "gen")
    names = classify(r"^(Vector|Shaft|Head) \| [a-z]+(#\d+)?$", meta["keys"])
    ms = metrics_for(names, meta["keys"], mw, pres, col, 1334, 1667, frame_off=1302)
    verdict, kinds = judge(ms)
    print("reference locked U3 B027 arrows: %s %s objects %d drawn_in %d"
          % (verdict, kinds, len(names), sum(m["drawn_in"] for m in ms)))
    ok &= verdict == "EMPHASIS"
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1

def u4(out_csv):
    meta, mw, pres, col = load_dump(os.path.join(PROJ, "unit4-build/dump"), "v3")
    keys = meta["keys"]
    takes = json.load(open(os.path.join(
        PROJ, "unit4-ravi-v2/work/audio/u4-v2.json")))["takes"]
    onset = {t["id"]: t["v2_frame"] for t in takes}
    ids = [b[0] for b in BEATS]
    rows = []
    for i, (beat, text, named) in enumerate(BEATS):
        f0 = onset[beat]
        f1 = (onset[ids[i + 1]] - 1) if i + 1 < len(ids) else 1962
        for thing, pattern, why in named:
            if pattern is None:
                rows.append([beat, f0, f1, thing, "UNJUDGED", "", 0, 0, why, text])
                continue
            names = classify(pattern, keys)
            if not names:
                raise SystemExit("REFUSED by name: pattern matched nothing: "
                                 "%s %s %s" % (beat, thing, pattern))
            ms = metrics_for(names, keys, mw, pres, col, f0, f1)
            verdict, kinds = judge(ms)
            best = max(ms, key=lambda m: m["pos_in"] + m["grow_in"] + m["col_in"])
            rows.append([beat, f0, f1, thing, verdict, "+".join(kinds),
                         len(names), sum(m["drawn_in"] for m in ms),
                         "best %s pos %.4f/%.4f grow %.3f/%.3f col %.3f/%.3f first %s"
                         % (best["name"], best["pos_in"], best["pos_pre"],
                            best["grow_in"], best["grow_pre"],
                            best["col_in"], best["col_pre"], best["first_drawn"]),
                         text])
    with open(out_csv, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["beat", "f0", "f1", "named_thing", "verdict", "kinds",
                    "objects", "drawn_in", "evidence", "words"])
        w.writerows(rows)
    from collections import Counter
    print("rows", len(rows), dict(Counter(r[4] for r in rows)))
    for r in rows:
        print(r[0], "f%d-%d" % (r[1], r[2]), r[3], r[4], r[5],
              "objects", r[6], "drawn", r[7], "|", r[8])
    return 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    ap.add_argument("--out", default=os.path.join(OUT, "naming.csv"))
    a = ap.parse_args()
    sys.exit(known_bad() if a.known_bad else u4(a.out))
