#!/usr/bin/env python3
"""Unit 4 naming-emphasis audit (read-only prep), redo round.

Standard (section_zero_standards, Missing animation, Hadi Dec 23 14:26):
when narration names/defines/compares something, the picture should
acknowledge it; a long still while a named thing is discussed is a gap.
Only necessary animation; question pauses / deliberate stillness quiet.
Movement contradicting the words (a mark rising while narration says
it stays put) is CONTRADICTS, never counted as emphasis.

Census: every naming row of every Unit 4 beat B036-B048 (locked texts;
beat windows from unit4-ravi-v2/work/audio/u4-v2.json v2_frame onsets).
Boat rows classify EVERY dump key carrying the boat name (arrow, card,
leader, pin, Model and Fleet shape members, .001/#2 suffix variants),
so no shape member is excluded unnamed; the census line proves
count_outside 0 per boat. The two-arrows row judges arrow members
only and names every excluded boat-name member in naming.csv.
Per-member drawn/absence is reported in members.csv and absent
members are named in naming.csv, so aggregation cannot mask ABSENT
members; size/history/speed are separate rows, never one aggregate.
Drawn = pres>0 and max world basis norm > 1e-3 (story-order def);
non-finite basis/position on a present frame is flagged per member.
Emphasis inside the beat window vs the 30 frames just before:
  APPEARS  first drawn inside window
  MOVES    position range in window > 0.02 u and > 2x pre-window range
  GROWS    basis-norm relative range in window > 5% and > 2x pre
  COLOUR   object-colour channel range in window > 0.05 and > 2x pre
Verdicts: EMPHASIS (any member), STILL (drawn, none), ABSENT (none
drawn in window), CONTRADICTS (expect-still row whose member moves),
UNJUDGED (named abstract thing).
  audit.py --known-bad  Fleet-shape/.001/still/absent/contradicts/NaN
                        plants through metrics_for+classify+judge,
                        locked Unit 3 B027 arrow naming measured
  audit.py --u4         census + naming.csv + members.csv
"""
import argparse, csv, json, os, re, sys
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
PRE = 30

def boat(boat_name):
    """Every dump key carrying the boat name, any member kind/suffix."""
    return r"^.*\b%s\b.*$" % boat_name

# beat, locked text, [(named thing, pattern or None, why, opts)]
# opts: expect_still (words say it stays put), boats (census/excluded)
BEATS = [
 ("B036", "We need a third number, pointing straight up from the tray.", [
   ("third number / up direction", r"^B036 \| Speed (axis|heading|study)(\.\d+)?(#\d+)?$", "", {}),
   ("tray", r"^(Tray|Grid • size and history)(\.\d+)?(#\d+)?$", "", {})]),
 ("B037", "Let this grid mark a reference speed. The speedboat points above it. The slower houseboat points below.", [
   ("grid / reference speed", r"^B037 \| (The speed reference|Parallel.*|Suspended XY)(\.\d+)?(#\d+)?$", "", {}),
   ("speedboat", boat("speedboat"), "", {"boats": ["speedboat"]}),
   ("houseboat", boat("houseboat"), "", {"boats": ["houseboat"]})]),
 ("B038", "Watch the speedboat rise. Its mark on the tray stays put. Speed changes without touching size or history.", [
   ("speedboat", boat("speedboat"), "", {"boats": ["speedboat"]}),
   ("mark on the tray", r"^Map pin \| speedboat(\.\d+)?(#\d+)?$", "",
    {"expect_still": True, "boats": ["speedboat"],
     "excluded_why": "only the tray mark is named; other speedboat members are the speedboat row"}),
   ("speed", r"^(B036 \| Speed axis|Indicator \| SPEED)(\.\d+)?(#\d+)?$", "", {}),
   ("size", r"^(Size axis|Size division.*|Indicator \| SIZE)(\.\d+)?(#\d+)?$", "", {}),
   ("history", r"^(History axis|History division.*|Indicator \| HISTORY)(\.\d+)?(#\d+)?$", "", {})]),
 ("B039", "What would our map look like if we gave every vessel a number for speed?", [
   ("map", None, "abstract: whole tray map, no single dump object", {}),
   ("every vessel", r"^(Vector \| [a-z]+|Fleet \| .*|Model \| .*)(\.\d+)?(#\d+)?$", "", {}),
   ("number for speed", r"^(B036 \| Speed axis|B039 \| Fine leader .*|B039 \| .*speed.*)(\.\d+)?(#\d+)?$", "", {})]),
 ("B040", "Let's keep a picture of this pattern, too.", [
   ("picture", r"^(B040 \| Photograph|Photo \| .*|B040 \| .*)$", "", {}),
   ("pattern", None, "abstract: arrow pattern, no single dump object", {})]),
 ("B041", "Which two arrows still point almost the same way?", [
   ("two arrows", r"^(Vector|Shaft|Head|Length) \| (houseboat|cutter)(\.\d+)?(#\d+)?$", "",
    {"boats": ["houseboat", "cutter"],
     "excluded_why": "not an arrow member (shape/card/leader/pin named excluded)"})]),
 ("B042", "Look at the houseboat and the cutter.", [
   ("houseboat", boat("houseboat"), "", {"boats": ["houseboat"]}),
   ("cutter", boat("cutter"), "", {"boats": ["cutter"]})]),
 ("B043", "This cutter patrols the coast. On our map, it comes close to the houseboat in size, history, and speed.", [
   ("cutter", boat("cutter"), "", {"boats": ["cutter"]}),
   ("coast", None, "no coast object in dump census names", {}),
   ("houseboat", boat("houseboat"), "", {"boats": ["houseboat"]}),
   ("size", r"^(Indicator \| SIZE|Size axis)(\.\d+)?(#\d+)?$", "", {}),
   ("history", r"^(Indicator \| HISTORY|History axis)(\.\d+)?(#\d+)?$", "", {}),
   ("speed", r"^(Indicator \| SPEED|B036 \| Speed axis)(\.\d+)?(#\d+)?$", "", {})]),
 ("B044", "But the houseboat was designed to be a home. Where does that purpose show up?", [
   ("houseboat", boat("houseboat"), "", {"boats": ["houseboat"]}),
   ("home / purpose", None, "abstract purpose; no purpose object until B045 register", {})]),
 ("B045", "Move it this way, and its size changes. This way changes its history. Lift it, and its speed changes.", [
   ("size", r"^(B045 \| (size|Highlight|SIZE|Size)|Indicator \| SIZE)(#\d+)?$", "", {}),
   ("history", r"^(B045 \| (history|Highlight\.001|HISTORY|History)|Indicator \| HISTORY)(#\d+)?$", "", {}),
   ("speed", r"^(B045 \| (speed|Highlight\.002|SPEED|Speed)|Indicator \| SPEED)(#\d+)?$", "", {})]),
 ("B046", "To give purpose a direction of its own, we'd need a fourth number.", [
   ("purpose", None, "abstract; fourth slot is the next row", {}),
   ("fourth number / direction", r"^(B046 \| .*|Indicator \| FOURTH)(\.\d+)?(#\d+)?$", "", {})]),
 ("B047", "Where could its arrow go? There's no direction left in this room that's perpendicular to all three.", [
   ("its arrow / trial direction", r"^(B047 \| Trial direction|Trial \| .*)$", "", {}),
   ("perpendicular / right angle", r"^(B047 \| Right angle.*|Right angle.*)$", "", {}),
   ("room", None, "workshop set, continuity, not a naming emphasis", {})]),
 ("B048", "Let's step inside the computer and look at our map another way.", [
   ("computer", r"^(Workshop \| CRT terminal and keyboard|CRT \| .*|B048 \| .*)$", "", {}),
   ("map", None, "abstract: whole map, phosphor projection is computer row", {})]),
]

def classify(pattern, keys):
    """Anchored, case-insensitive; extra members classify and are judged."""
    if pattern is None:
        return []
    rx = re.compile(pattern, re.I)
    return [k for k in keys if rx.match(k)]

def member_kinds(m):
    kinds = set()
    if not m["drawn_in"]:
        return kinds
    if m["appears"]:
        kinds.add("APPEARS")
    if m["pos_in"] > 0.02 and m["pos_in"] > 2 * m["pos_pre"]:
        kinds.add("MOVES")
    if m["grow_in"] > 0.05 and m["grow_in"] > 2 * m["grow_pre"]:
        kinds.add("GROWS")
    if m["col_in"] > 0.05 and m["col_in"] > 2 * m["col_pre"]:
        kinds.add("COLOUR")
    return kinds

def judge(metrics, expect_still=False):
    """metrics: list of per-object dicts. Returns (verdict, kinds)."""
    if not metrics:
        return "ABSENT", []
    kinds = set()
    for m in metrics:
        kinds |= member_kinds(m)
    if expect_still and kinds:
        return "CONTRADICTS", sorted(kinds)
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
        present = np.asarray(pres[:, k]) > 0
        drawn = present & np.isfinite(basis) & (basis > 1e-3)
        pos = m[:, :, 3]
        c = np.asarray(col[:, k], dtype=np.float64)
        def rng(arr, a, b, mask):
            if b <= a or not mask[a:b].any():
                return 0.0
            seg = arr[a:b][mask[a:b]]
            seg = seg[np.isfinite(seg).all(axis=1)] if seg.ndim > 1 else seg[np.isfinite(seg)]
            return float(np.ptp(seg, axis=0).max()) if seg.size else 0.0
        def grow(a, b):
            if b <= a or not drawn[a:b].any():
                return 0.0
            seg = basis[a:b][drawn[a:b]]
            return float(np.ptp(seg) / max(seg.max(), 1e-9))
        first = int(np.argmax(drawn)) + 1 + frame_off if drawn.any() else None
        z_in = pos[ia:ib, 2][drawn[ia:ib]] if ib > ia else np.array([])
        z_pre = pos[pa:pb, 2][drawn[pa:pb]] if pb > pa else np.array([])
        out.append({
            "name": name, "drawn_in": bool(drawn[ia:ib].any()),
            "appears": bool(first is not None and f0 <= first <= f1),
            "first_drawn": first,
            "pos_in": rng(pos, ia, ib, drawn), "pos_pre": rng(pos, pa, pb, drawn),
            "grow_in": grow(ia, ib), "grow_pre": grow(pa, pb),
            "col_in": rng(c, ia, ib, drawn), "col_pre": rng(c, pa, pb, drawn),
            "nonfinite_in": int((present[ia:ib] & ~np.isfinite(basis[ia:ib])).sum()),
            "z_pre_end": float(z_pre[-1]) if z_pre.size else None,
            "z_in_min": float(z_in.min()) if z_in.size else None,
            "z_in_max": float(z_in.max()) if z_in.size else None})
    return out

def known_bad():
    # Synthetic dump through metrics_for + classify + judge together:
    # Fleet shape member appears/grows, .001 member still, card absent.
    keys = ["Vector | planted", "Fleet | Planted", "Vector | planted.001",
            "Word | planted", "Vector | stillboat", "Fleet | Stillboat",
            "Vector | absentboat", "Map pin | markboat", "Vector | nanboat"]
    nf, nk = 80, len(keys)
    mw = np.zeros((nf, nk, 3, 4)); pres = np.zeros((nf, nk), dtype=np.uint8)
    col = np.zeros((nf, nk, 4))
    for k in range(nk):
        mw[:, k, 0, 0] = mw[:, k, 1, 1] = mw[:, k, 2, 2] = 1.0
        pres[:, k] = 1
    pres[:, keys.index("Word | planted")] = 0
    pres[:, keys.index("Vector | absentboat")] = 0
    fk = keys.index("Fleet | Planted")
    pres[:49, fk] = 0                       # appears f50, inside window
    mw[49:, fk, 0, 0] = np.linspace(0.01, 1.0, nf - 49)  # grows
    mw[40:, keys.index("Map pin | markboat"), 2, 3] = np.linspace(0, 0.3, nf - 40)
    mw[:, keys.index("Vector | nanboat")] = np.nan
    ok = True
    cases = [
        ("planted Fleet-shape naming", boat("planted"), False, "EMPHASIS"),
        ("planted still naming", boat("stillboat"), False, "STILL"),
        ("planted absent naming", boat("absentboat"), False, "ABSENT"),
        ("planted stays-put mark rising", r"^Map pin \| markboat(\.\d+)?(#\d+)?$",
         True, "CONTRADICTS"),
        ("planted NaN-basis naming", boat("nanboat"), False, "ABSENT"),
    ]
    for label, pattern, expect_still, want in cases:
        names = classify(pattern, keys)
        ms = metrics_for(names, keys, mw, pres, col, 41, 80)
        verdict, kinds = judge(ms, expect_still=expect_still)
        absent = [m["name"] for m in ms if not m["drawn_in"]]
        print("%s: %s %s (want %s) members %s absent %s nonfinite %d"
              % (label, verdict, kinds, want, names, absent,
                 sum(m["nonfinite_in"] for m in ms)))
        ok &= verdict == want
        if label.startswith("planted Fleet"):
            ok &= "Fleet | Planted" in names and "Vector | planted.001" in names
            ok &= absent == ["Word | planted"]
    # locked Unit 3 reference: B027 "Now draw an arrow..." f1334, C3 dump
    meta, mw3, pres3, col3 = load_dump(os.path.join(PROJ, "unit3-build/dump-gen-c03"), "gen")
    names = classify(r"^(Vector|Shaft|Head) \| [a-z]+(\.\d+)?(#\d+)?$", meta["keys"])
    ms = metrics_for(names, meta["keys"], mw3, pres3, col3, 1334, 1667, frame_off=1302)
    verdict, kinds = judge(ms)
    print("reference locked U3 B027 arrows: %s %s objects %d drawn_in %d"
          % (verdict, kinds, len(names), sum(m["drawn_in"] for m in ms)))
    ok &= verdict == "EMPHASIS"
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1

def u4(out_csv, members_csv):
    meta, mw, pres, col = load_dump(os.path.join(PROJ, "unit4-build/dump"), "v3")
    keys = meta["keys"]
    takes = json.load(open(os.path.join(
        PROJ, "unit4-ravi-v2/work/audio/u4-v2.json")))["takes"]
    onset = {t["id"]: t["v2_frame"] for t in takes}
    ids = [b[0] for b in BEATS]
    rows, member_rows = [], []
    for boat_name in ("speedboat", "houseboat", "cutter"):
        all_named = classify(boat(boat_name), keys)
        print("census %s keys %d count_outside %d"
              % (boat_name, len(all_named),
                 len([k for k in keys if re.search(r"\b%s\b" % boat_name, k, re.I)
                      and k not in all_named])))
    for i, (beat, text, named) in enumerate(BEATS):
        f0 = onset[beat]
        f1 = (onset[ids[i + 1]] - 1) if i + 1 < len(ids) else 1962
        for thing, pattern, why, opts in named:
            if pattern is None:
                rows.append([beat, f0, f1, thing, "UNJUDGED", "", 0, 0, "", "", why, text])
                continue
            names = classify(pattern, keys)
            if not names:
                raise SystemExit("REFUSED by name: pattern matched nothing: "
                                 "%s %s %s" % (beat, thing, pattern))
            ms = metrics_for(names, keys, mw, pres, col, f0, f1)
            verdict, kinds = judge(ms, expect_still=opts.get("expect_still", False))
            absent = [m["name"] for m in ms if not m["drawn_in"]]
            excluded = []
            for boat_name in opts.get("boats", []):
                excluded += [k for k in classify(boat(boat_name), keys)
                             if k not in names]
            best = max(ms, key=lambda m: m["pos_in"] + m["grow_in"] + m["col_in"])
            evidence = ("best %s pos %.4f/%.4f grow %.3f/%.3f col %.3f/%.3f first %s"
                        % (best["name"], best["pos_in"], best["pos_pre"],
                           best["grow_in"], best["grow_pre"],
                           best["col_in"], best["col_pre"], best["first_drawn"]))
            if opts.get("expect_still"):
                evidence += (" z_pre_end %.3f z_in %.3f..%.3f"
                             % (best["z_pre_end"], best["z_in_min"], best["z_in_max"]))
            rows.append([beat, f0, f1, thing, verdict, "+".join(kinds),
                         len(names), sum(m["drawn_in"] for m in ms),
                         ";".join(absent),
                         (";".join(excluded) + " [" + opts.get("excluded_why", "") + "]")
                         if excluded else "",
                         evidence, text])
            for m in ms:
                mk = member_kinds(m)
                member_rows.append([beat, thing, m["name"],
                                    "EMPHASIS" if mk else
                                    ("STILL" if m["drawn_in"] else "ABSENT"),
                                    "+".join(sorted(mk)), m["first_drawn"],
                                    "%.4f" % m["pos_in"], "%.4f" % m["pos_pre"],
                                    "%.3f" % m["grow_in"], "%.3f" % m["grow_pre"],
                                    m["nonfinite_in"]])
    with open(out_csv, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["beat", "f0", "f1", "named_thing", "verdict", "kinds",
                    "objects", "drawn_in", "absent_members", "excluded_members",
                    "evidence", "words"])
        w.writerows(rows)
    with open(members_csv, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["beat", "named_thing", "member", "member_verdict", "kinds",
                    "first_drawn", "pos_in", "pos_pre", "grow_in", "grow_pre",
                    "nonfinite_in"])
        w.writerows(member_rows)
    from collections import Counter
    print("rows", len(rows), dict(Counter(r[4] for r in rows)),
          "member_rows", len(member_rows),
          dict(Counter(r[3] for r in member_rows)))
    for r in rows:
        print(r[0], "f%d-%d" % (r[1], r[2]), r[3], r[4], r[5],
              "objects", r[6], "drawn", r[7], "absent", r[8] or "none",
              "|", r[10])
    for r in member_rows:
        if r[0] in ("B038", "B043", "B044") and r[3] == "EMPHASIS":
            print("member", r[0], r[1], r[2], r[3], r[4], "first", r[5],
                  "pos", r[6], "grow", r[8])
    return 0

def spans():
    meta, mw, pres, col = load_dump(os.path.join(PROJ, "unit4-build/dump"), "v3")
    keys = meta["keys"]
    for name, f0, f1 in [("Size axis",338,534),("History axis",338,534),
                         ("B036 | Speed axis",338,534),("Size division",338,534),
                         ("Indicator | SIZE",338,534),
                         ("Size axis",980,1172),("History axis",980,1172),
                         ("Indicator | SIZE",980,1172),
                         ("Indicator | HISTORY",980,1172),
                         ("Indicator | SPEED",980,1172),
                         ("B036 | Speed axis",980,1172)]:
        k = keys.index(name)
        m = np.asarray(mw[:, k], dtype=np.float64)
        basis = np.linalg.norm(m[:, :, :3], axis=1).max(axis=1)
        drawn = (np.asarray(pres[:, k]) > 0) & np.isfinite(basis) & (basis > 1e-3)
        idx = np.flatnonzero(drawn)
        print("%s drawn %d first %d last %d in f%d-%d %d"
              % (name, drawn.sum(), idx[0]+1, idx[-1]+1, f0, f1,
                 drawn[f0-1:f1].sum()))
    return 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    ap.add_argument("--spans", action="store_true")
    ap.add_argument("--out", default=os.path.join(OUT, "naming.csv"))
    ap.add_argument("--members", default=os.path.join(OUT, "members.csv"))
    a = ap.parse_args()
    sys.exit(known_bad() if a.known_bad else spans() if a.spans else u4(a.out, a.members))
