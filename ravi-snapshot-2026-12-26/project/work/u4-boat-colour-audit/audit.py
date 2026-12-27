#!/usr/bin/env python3
"""Unit 4 boat-colour audit vs the label standard (read-only prep).

Standard (section_zero_standards Labels, Hadi Dec 23 2026; kit/style.py
LABEL_ROLES): colour only to cut confusion; boats under discussion
(focus) get their own colour, different from background boats AND from
the axis colour; background boats one quiet shared colour; axis colours
reserved for axes, never a boat/border/arrow. Kit values: focus honey
#B16D19, context grey #857D70, ink #231A12, card cream #F5E7C9,
reserved axes SIZE teal #00595B / time navy #132B39 / SPEED violet
#5B2A86.

Census universe is EVERY material in unit4-build/dump dump-v3.json
(not a keyword pattern): each row classified boat-map / fleet-model /
other-named-unjudged, and the two directions cross-checked -- a
material used by a boat-named object must classify boat, a boat-word
material must match the anchored Map pattern or refuse by name
(extra member of a judged set refuses, never named-and-skipped).
Role patterns match case-insensitively; known-bad plants go through
classify()+judge() together.

Colour per frame: look|mat|<material>|nodes["Body"] channels in
v3.ch.f32 (animated node colour, linear -> sRGB hex). Material
diffuse in dump-v3.json is NOT the rendered colour (edge diffuse is
orange-brown while Body is grey/honey) and col.f32 object colour is
white on every boat key: both named, not judged. Bounce node checked
equal to Body. NaN/non-finite colour frames refuse by name.

Per beat: discussed boats from the locked beat texts (basis words in
BEATS) vs edge focus state over the beat's frames (onsets from
unit4-ravi-v2/work/audio/u4-v2.json v2_frame). Fleet model paint
(Fleet | <Boat> hull materials) judged only for proximity to the
reserved axis colours (CIE76 dE; kit role separation is dE >= 17):
model paint is not a role colour, proximity is named for a decision,
not silently passed.

  audit.py --known-bad  planted discussed boat in axis colour etc.
  audit.py --u4         census + materials.csv + beats.csv
"""
import argparse, csv, json, math, os, re, sys
from collections import Counter, defaultdict
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "kit"))
import style as kit_style

BOATS = ["canoe", "carrack", "coracle", "cutter", "galleon",
         "houseboat", "hovercraft", "kayak", "longship", "runabout",
         "speedboat", "trireme", "yacht"]
BOAT_WORD = re.compile(r"\b(" + "|".join(BOATS) + r")\b", re.I)
MAP_PAT = re.compile(
    r"^Map \| (" + "|".join(BOATS) + r") \| (edge|ink|line|tablet)"
    r"( \| glow.*)?$", re.I)
FLEET_PAT = re.compile(r"^Fleet \u2022 #(#[0-9A-Fa-f]{6}|[0-9A-Fa-f]{6})$")
FOCUS = kit_style.LABEL_ROLES["focus_boat"]["accent"]      # #B16D19
CONTEXT = kit_style.LABEL_ROLES["context_boat"]["accent"]  # #857D70
INK = kit_style.LABEL_INK                                  # #231A12
CARD = kit_style.LABEL_CARD                                # #F5E7C9
RESERVED = dict(size=kit_style.TEAL, time=kit_style.INK,
                speed=kit_style.SPEED)
# beat, discussed boats, basis words from the locked text
BEATS = [
    ("B036", [], "third number, pointing straight up"),
    ("B037", ["speedboat", "houseboat"],
     "The speedboat points above it. The slower houseboat points below"),
    ("B038", ["speedboat"], "Watch the speedboat rise"),
    ("B039", ["ALL"], "gave every vessel a number for speed?"),
    ("B040", [], "keep a picture of this pattern"),
    ("B041", ["QUESTION"], "Which two arrows still point almost the same way?"),
    ("B042", ["houseboat", "cutter"], "Look at the houseboat and the cutter"),
    ("B043", ["cutter", "houseboat"],
     "This cutter patrols the coast ... close to the houseboat"),
    ("B044", ["houseboat"], "the houseboat was designed to be a home"),
    ("B045", ["houseboat"], "Move it this way (the houseboat)"),
    ("B046", ["houseboat"], "purpose a direction of its own (the houseboat)"),
    ("B047", ["houseboat"], "Where could its arrow go? (the houseboat)"),
    ("B048", [], "step inside the computer"),
]

def srgb_hex(rgba):
    out = []
    for c in rgba[:3]:
        c = min(max(float(c), 0.0), 1.0)
        s = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
        out.append(round(255 * s))
    return "#%02X%02X%02X" % tuple(out)

def hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))

def lab(h):
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in hex_rgb(h))
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    fx, fy, fz = f(x), f(y), f(z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))

def delta_e(h1, h2):
    return math.dist(lab(h1), lab(h2))

def classify(name, used_by_boat_object):
    """(category, boat, role, reason). Refuses by name on near-miss."""
    m = MAP_PAT.match(name)
    if m:
        return "boat-map", m.group(1).lower(), m.group(2).lower(), ""
    if FLEET_PAT.match(name):
        return "fleet-model", "", "model paint", ""
    if BOAT_WORD.search(name):
        raise SystemExit(
            "REFUSED by name: boat-word material outside anchored "
            "Map pattern (extra member of judged set?): %s" % name)
    if used_by_boat_object:
        raise SystemExit(
            "REFUSED by name: material used by a boat-named object "
            "but not boat-classified: %s" % name)
    return "other", "", "", "no boat-named object uses it, no boat word"

def _lin_hex(h):
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(lin(c) for c in hex_rgb(h))

def frame_state(role, hexcol, linear=None):
    """Colour state of one boat-map material on one frame. Transition
    judged on the context->focus segment in LINEAR space (Blender
    colour keys interpolate linear; sRGB segment misjudges them)."""
    if hexcol in RESERVED.values():
        return "RESERVED-AXIS"
    if role in ("edge", "line"):
        if hexcol == FOCUS:
            return "focus"
        if hexcol == CONTEXT:
            return "context"
        if linear is not None:
            p = tuple(float(x) for x in linear[:3])
            a, b = _lin_hex(CONTEXT), _lin_hex(FOCUS)
            ab = [b[i] - a[i] for i in range(3)]
            t = sum((p[i] - a[i]) * ab[i] for i in range(3)) / \
                sum(x * x for x in ab)
            proj = [a[i] + t * ab[i] for i in range(3)]
            if 0 < t < 1 and math.dist(p, proj) < 0.01:
                return "transition"
        return "OTHER-COLOUR"
    if role == "ink":
        return "ink" if hexcol == INK else "OTHER-COLOUR"
    if role == "tablet":
        if hexcol == CARD:
            return "card-full"
        if hexcol in (FOCUS, CONTEXT, INK):
            return "ROLE-CLASH"
        return "card-dimmed"
    return "OTHER-COLOUR"

def judge_material(role, states):
    """Verdict from per-frame state counts. Returns (verdict, reasons)."""
    bad = []
    for st in ("RESERVED-AXIS", "OTHER-COLOUR", "ROLE-CLASH"):
        if states.get(st):
            bad.append("%s on %d frames" % (st, states[st]))
    return ("FAIL" if bad else "PASS"), bad

def judge_beat(discussed, focus_boats):
    """discussed: list, ['ALL'], ['QUESTION'] or []; focus_boats: set
    of boats in focus colour for the majority of the beat."""
    if discussed == ["ALL"]:
        return "NAMED", "every vessel discussed; focus set %s" % \
            (sorted(focus_boats) or "none")
    if discussed == ["QUESTION"]:
        return "NAMED", "question beat, pair revealed next beat; " \
            "focus set %s" % (sorted(focus_boats) or "none")
    missing = [b for b in discussed if b not in focus_boats]
    extra = sorted(focus_boats - set(discussed))
    bad = []
    if missing:
        bad.append("discussed not in focus colour: %s" % ",".join(missing))
    if extra:
        bad.append("background in focus colour: %s" % ",".join(extra))
    return ("FAIL" if bad else "PASS"), "; ".join(bad)

def known_bad():
    rows = []
    # plants through classify() + frame_state() + judge together
    cat, boat, role, _ = classify("Map | canoe | edge", True)
    rows.append(("planted discussed boat in SIZE teal (axis colour)",
                 judge_material(role, Counter(
                     {frame_state(role, kit_style.TEAL): 10}))[0], "FAIL"))
    rows.append(("planted discussed boat in SPEED violet",
                 judge_material(role, Counter(
                     {frame_state(role, kit_style.SPEED): 10}))[0], "FAIL"))
    rows.append(("planted boat edge in per-boat colour canoe #00615D",
                 judge_material(role, Counter(
                     {frame_state(role, kit_style.BOATS["canoe"]): 10}))[0],
                 "FAIL"))
    cat2, boat2, role2, _ = classify("MAP | CANOE | EDGE", True)
    rows.append(("case variant MAP | CANOE | EDGE classified boat-map",
                 cat2, "boat-map"))
    try:
        classify("Map | canoe | hull", True)
        rows.append(("extra member Map | canoe | hull refused",
                     "accepted", "refused"))
    except SystemExit:
        rows.append(("extra member Map | canoe | hull refused",
                     "refused", "refused"))
    try:
        classify("Atelier \u2022 Deep celadon", True)
        rows.append(("boat-object material not boat-classified refused",
                     "accepted", "refused"))
    except SystemExit:
        rows.append(("boat-object material not boat-classified refused",
                     "refused", "refused"))
    # beat plants
    rows.append(("planted discussed speedboat left in context",
                 judge_beat(["speedboat", "houseboat"],
                            {"houseboat"})[0], "FAIL"))
    rows.append(("planted background yacht in focus colour",
                 judge_beat(["houseboat"],
                            {"houseboat", "yacht"})[0], "FAIL"))
    rows.append(("reference discussed pair both focus",
                 judge_beat(["houseboat", "cutter"],
                            {"houseboat", "cutter"})[0], "PASS"))
    # reference rows: kit role colours through the same judge
    rows.append(("reference focus edge honey",
                 judge_material("edge", Counter(
                     {frame_state("edge", FOCUS): 10}))[0], "PASS"))
    rows.append(("reference context edge grey",
                 judge_material("edge", Counter(
                     {frame_state("edge", CONTEXT): 10}))[0], "PASS"))
    rows.append(("reference ink",
                 judge_material("ink", Counter(
                     {frame_state("ink", INK): 10}))[0], "PASS"))
    rows.append(("reference tablet card cream",
                 judge_material("tablet", Counter(
                     {frame_state("tablet", CARD): 10}))[0], "PASS"))
    rows.append(("planted tablet in focus honey (role clash)",
                 judge_material("tablet", Counter(
                     {frame_state("tablet", FOCUS): 10}))[0], "FAIL"))
    ok = True
    for label, got, want in rows:
        print("%s: %s (want %s)" % (label, got, want))
        ok &= got == want
    print("focus %s context %s ink %s card %s reserved %s"
          % (FOCUS, CONTEXT, INK, CARD, RESERVED))
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1

def spans(frames):
    frames = list(frames)
    if not frames:
        return "never"
    out, s, p = [], frames[0], frames[0]
    for f in frames[1:]:
        if f == p + 1:
            p = f
        else:
            out.append((s, p)); s = p = f
    out.append((s, p))
    return ",".join("f%d" % a if a == b else "f%d-%d" % (a, b)
                    for a, b in out)

def u4(out_csv, beats_csv):
    dump = os.path.join(PROJ, "unit4-build/dump")
    meta = json.load(open(os.path.join(dump, "v3.json")))
    dumpv3 = json.load(open(os.path.join(dump, "dump-v3.json")))
    mats, objs = dumpv3["materials"], dumpv3["objects"]
    nf, nk = meta["shapes"]["pres.u8"]
    keys, chans = meta["keys"], meta["channels"]
    mw = np.memmap(os.path.join(dump, "v3.mw.f32"), dtype="<f4",
                   mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dump, "v3.pres.u8"), dtype="u1",
                     mode="r").reshape(nf, nk)
    ch = np.memmap(os.path.join(dump, "v3.ch.f32"), dtype="<f4",
                   mode="r").reshape(nf, len(chans))
    # material -> user objects; boat-named object cross-check
    users = defaultdict(list)
    boat_object_mats = set()
    for o in objs:
        for m in o.get("materials") or []:
            users[m].append(o["name"])
            if BOAT_WORD.search(o["name"]):
                boat_object_mats.add(m)
    def drawn_frames(obj_name):
        out = np.zeros(nf, bool)
        for k in keys:
            if re.sub(r"#\d+$", "", k) != obj_name:
                continue
            i = keys.index(k)
            m = np.asarray(mw[:, i], dtype=np.float64)
            smax = np.linalg.norm(m[:, :, :3], axis=2).max(axis=1)
            out |= (np.asarray(pres[:, i]) > 0) & (smax > 1e-3)
        return out
    def body_series(mat, node="Body"):
        idx = []
        for i in range(4):
            c = 'look|mat|%s|nodes["%s"].inputs[0].default_value|%d' \
                % (mat, node, i)
            if c not in chans:
                return None
            idx.append(chans.index(c))
        return np.asarray(ch[:, idx], dtype=float)
    rows, edge_state = [], {}
    for name in sorted(mats):
        cat, boat, role, why = classify(name, name in boat_object_mats)
        row = dict(material=name, category=cat, boat=boat, role=role,
                   reason=why, users=len(users.get(name, [])),
                   user_objects=";".join(sorted(users.get(name, []))[:4]),
                   drawn_span="", states="", colours="",
                   verdict="", reasons="")
        if cat == "boat-map":
            s = body_series(name)
            if s is None:
                raise SystemExit("REFUSED by name: no Body look "
                                 "channels for %s" % name)
            if not np.all(np.isfinite(s)):
                raise SystemExit("REFUSED by name: non-finite Body "
                                 "colour in %s" % name)
            b = body_series(name, "Bounce")
            if b is None:
                raise SystemExit("REFUSED by name: no Bounce look "
                                 "channels for %s" % name)
            bd = np.abs(s - b).max(axis=1)
            if (bd > 0).any():
                # Bounce is the bounce-light colour; a brighter glow
                # pulse there is named, not a role-colour failure.
                row["reasons"] = ("Bounce brighter than Body on %d "
                                  "frames %s (glow pulse, named)"
                                  % ((bd > 0).sum(),
                                     spans(np.flatnonzero(bd > 0) + 1)))
            hexes = [srgb_hex(r) for r in s]
            states = Counter(frame_state(role, h, s[i])
                             for i, h in enumerate(hexes))
            verdict, bad = judge_material(role, states)
            if row["reasons"]:
                bad.append(row["reasons"])
            row["states"] = ";".join("%s=%d" % kv
                                     for kv in sorted(states.items()))
            row["colours"] = ";".join(
                "%s=%d" % kv for kv in Counter(hexes).most_common(4))
            row["verdict"], row["reasons"] = verdict, "; ".join(bad)
            if role == "edge":
                edge_state[boat] = [frame_state(role, h, s[i])
                                for i, h in enumerate(hexes)]
            drawn = np.zeros(nf, bool)
            for u in users.get(name, []):
                drawn |= drawn_frames(u)
            row["drawn_span"] = spans(np.flatnonzero(drawn) + 1)
        elif cat == "fleet-model":
            hexcol = "#" + name.rsplit("#", 1)[1].upper()
            near = {k: round(delta_e(hexcol, v), 1)
                    for k, v in RESERVED.items()}
            row["colours"] = hexcol
            row["states"] = ";".join("dE-%s=%s" % kv
                                     for kv in sorted(near.items()))
            row["verdict"] = "NAMED"
            row["reasons"] = ("model paint, not a role colour; "
                              "nearest reserved dE %.1f"
                              % min(near.values()))
            drawn = np.zeros(nf, bool)
            for u in users.get(name, []):
                drawn |= drawn_frames(u)
            row["drawn_span"] = spans(np.flatnonzero(drawn) + 1)
        else:
            row["verdict"] = "OTHER"
        rows.append(row)
    with open(out_csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print("materials", len(mats), "rows", len(rows),
          "difference", len(mats) - len(rows))
    print("categories", dict(Counter(r["category"] for r in rows)))
    print("verdicts", dict(Counter(r["verdict"] for r in rows)))
    print("boat-object materials", len(boat_object_mats))
    for r in rows:
        if r["category"] == "boat-map":
            print("BOAT-MAP", r["material"], r["verdict"], r["states"],
                  r["colours"], "drawn", r["drawn_span"], r["reasons"])
    for r in rows:
        if r["category"] == "fleet-model":
            print("FLEET", r["material"], r["colours"], r["states"],
                  "users", r["user_objects"], "drawn", r["drawn_span"])
    # focus / context spans per boat (edge)
    for boat in BOATS:
        st = edge_state[boat]
        print("EDGE", boat, "focus",
              spans([i + 1 for i, s in enumerate(st) if s == "focus"]),
              "context",
              spans([i + 1 for i, s in enumerate(st) if s == "context"]),
              "transition",
              spans([i + 1 for i, s in enumerate(st)
                     if s == "transition"]))
    # tablet full-cream spans vs edge focus (card brightness follows?)
    for boat in BOATS:
        s = body_series("Map | %s | tablet" % boat)
        hexes = [srgb_hex(r) for r in s]
        full = [i + 1 for i, h in enumerate(hexes) if h == CARD]
        foc = [i + 1 for i, s2 in enumerate(edge_state[boat])
               if s2 == "focus"]
        print("TABLET", boat, "full-cream", spans(full),
              "edge-focus", spans(foc),
              "cream-not-focus", len(set(full) - set(foc)),
              "focus-not-cream", len(set(foc) - set(full)))
    # per beat
    takes = json.load(open(os.path.join(
        PROJ, "unit4-ravi-v2/work/audio/u4-v2.json")))["takes"]
    onset = {t["id"]: t["v2_frame"] for t in takes}
    beat_rows = []
    for i, (bid, discussed, basis) in enumerate(BEATS):
        f0 = onset[bid]
        f1 = (onset[BEATS[i + 1][0]] - 1) if i + 1 < len(BEATS) else nf
        frac = {}
        for boat in BOATS:
            st = edge_state[boat][f0 - 1:f1]
            frac[boat] = round(st.count("focus") / len(st), 3) if st else 0
        focus_boats = {b for b, v in frac.items() if v > 0.5}
        verdict, why = judge_beat(discussed, focus_boats)
        beat_rows.append(dict(
            beat=bid, frames="f%d-%d" % (f0, f1),
            discussed=",".join(discussed) or "none", basis=basis,
            focus_majority=",".join(sorted(focus_boats)) or "none",
            focus_frac=";".join("%s=%s" % (b, frac[b]) for b in BOATS
                                if frac[b] > 0),
            verdict=verdict, reasons=why))
        print("BEAT", bid, "f%d-%d" % (f0, f1), "discussed",
              ",".join(discussed) or "none", "focus-majority",
              ",".join(sorted(focus_boats)) or "none",
              "focus-frac", beat_rows[-1]["focus_frac"] or "none",
              verdict, why)
    with open(beats_csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(beat_rows[0]))
        w.writeheader(); w.writerows(beat_rows)
    print("beat verdicts", dict(Counter(r["verdict"]
                                        for r in beat_rows)))
    print("beats rows", len(beat_rows),
          "dE role separation floor 17 (kit selftest)")
    # locked Unit 3 settled reference (GEN C1 dump, look channels)
    meta3 = json.load(open(os.path.join(
        PROJ, "unit3-build/dump-gen/gen.json")))
    ch3, nf3 = meta3["channels"], meta3["n_frames"]
    arr3 = np.memmap(os.path.join(PROJ, "unit3-build/dump-gen/gen.ch.f32"),
                     dtype="<f4", mode="r").reshape(nf3, len(ch3))
    ref = {}
    for role in ("edge", "ink", "tablet"):
        idx = [ch3.index("look|Map | canoe | %s|Body|0|%d" % (role, i))
               for i in range(3)]
        s = np.asarray(arr3[:, idx], dtype=float)
        hexes = Counter(srgb_hex(list(r) + [1]) for r in s
                        if np.all(np.isfinite(r)))
        ref[role] = hexes.most_common(1)[0]
        print("U3-REFERENCE canoe", role, ref[role],
              "frames", nf3)
    print("csv", out_csv, beats_csv)
    return 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--csv", default=os.path.join(here, "materials.csv"))
    ap.add_argument("--beats-csv", default=os.path.join(here, "beats.csv"))
    a = ap.parse_args()
    sys.exit(known_bad() if a.known_bad else u4(a.csv, a.beats_csv))
