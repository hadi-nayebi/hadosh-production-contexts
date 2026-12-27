#!/usr/bin/env python3
"""Unit 4 arrow-standard audit, redo (read-only prep).

Redo of U4-ARROW-STANDARD-AUDIT (review shortcut Dec 26): pairs()
hand-listed the non-boat pairs and nothing asserted every classified
head/shaft is paired or named-unpaired, so the B045 history highlight
rod was counted judged while unpaired and undecided, and an extra
Arrowhead.099 plant classified head and dropped silently.  This redo
adds the completeness assert (extra/duplicate/wrong-class members
refuse by name through classify+pairs+judge), judges the history rod
FAIL-NO-HEAD as a named-unpaired row, names the synonym near-misses
(Indicator rods, pencil tip) in the census, judges head base/len
(needle-head plant), and corrects the census judged count to the
heads+shafts actually judged (rigs are named unjudged).

Rule (section_zero_standards Arrows, Hadi Dec 23 14:26; kit/arrows.py):
arrowheads about twice their old size; new proportion head length
8.5x shaft diameter, base 0.80x head length; kit needs-upgrade line
head_len < 8.5 * shaft_d * 0.9.  Flat line arrows fine in flat 2D;
3D/computer-space arrows truly 3D: round shaft + cone head (both
transverse dims equal, not one flat).  Unit 4 is computer space.

Census: every dump key matching the broad arrow pattern is classified
by anchored patterns (head / shaft / rig / near-miss named); an
unclassified match refuses by name.  Pairs: each head with its shaft
(parent rig for boats, rail/spindle/highlight rod for axes).
Measured per pair: local head len/base, shaft dia, local ratio,
world ratio median/min/max over grown drawn frames (head basis
> 0.5), shape class from transverse dims.  NaN refuses by name.
"""
import csv, json, math, os, re, sys
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
DUMP = os.path.join(PROJ, "unit4-build", "dump")
RATIO_MIN = 8.5 * 0.9          # kit/arrows.py needs-upgrade line
BASE_PER_LEN = 0.80
BROAD = re.compile(r"arrow|vector|shaft|head|rail|spindle|length|"
                   r"major axis|highlight|indicator|pencil", re.I)
BOATS = ("galleon|yacht|runabout|canoe|kayak|coracle|longship|trireme|"
         "carrack|hovercraft|houseboat|speedboat|cutter")
CLASSES = [
    ("head", re.compile(r"^(Arrowhead(\.\d+)?|(Size|History|Speed) \| Arrow)$")),
    ("shaft", re.compile(r"^(Shaft \| (" + BOATS + r")|(Size|History|Speed) \| Rail|"
                         r"Spindle \| inlay|B045 \| Highlight(\.\d+)?)$")),
    ("rig", re.compile(r"^(Vector|Length|Head) \| (" + BOATS + r")$")),
    ("near-miss", re.compile(r"^(Direction \| head|B036 \| Speed heading|Major axis(\.\d+)?|"
                             r"Panel rail(\.\d+)?|Indicator \| (SIZE|HISTORY|SPEED|FOURTH)|"
                             r"B004 \| Pencil • tip drives the stroke|Cedar pencil)$")),
]
NEAR_REASON = {"B036 | Speed heading": "axis heading label, label audit scope",
               "Direction | head": "flat curl head, never drawn in Unit 4",
               "Major axis": "grid axis bar, judged by grid audit",
               "Panel rail": "set panel rail, not an arrow shaft",
               "Indicator |": "register indicator rod, no head, dashed-line audit scope",
               "B004 | Pencil": "pencil tip prop, not an arrowhead",
               "Cedar pencil": "pencil prop, not an arrow"}
# Classified head/shaft members with no pair, each judged by name.
# A member here is a verdict, not a skip: the completeness assert
# refuses any classified head/shaft neither paired nor listed here.
NAMED_UNPAIRED = {
    "B045 | Highlight.001":
        "FAIL-NO-HEAD history highlight rod, parent B045 | history; "
        "size/speed siblings each carry an arrowhead, history none"}


def classify(name):
    for cls, pat in CLASSES:
        if pat.match(name):
            return cls
    return None


def shape_class(dims):
    """Round = two transverse dims (the non-length axes) near-equal
    and both real; flat = one transverse dim near zero / far smaller."""
    d = sorted(dims)
    if not all(math.isfinite(x) for x in dims):
        return "NONFINITE"
    if d[1] <= 0:
        return "FLAT"
    return "ROUND" if d[0] / d[1] > 0.5 else "FLAT"


def judge(head_len, head_base, shaft_d, head_shape, shaft_shape):
    vals = [head_len, head_base, shaft_d]
    if not all(math.isfinite(v) and v > 0 for v in vals):
        return "REFUSE-NONFINITE"
    if head_shape != "ROUND" or shaft_shape != "ROUND":
        return "FAIL-FLAT-IN-3D"
    if head_len / shaft_d < RATIO_MIN:
        return "FAIL-SMALL-HEAD"
    if head_base / head_len < BASE_PER_LEN * 0.9:
        return "FAIL-NARROW-BASE"
    return "PASS"


def load():
    meta = json.load(open(os.path.join(DUMP, "v3.json")))
    geom = json.load(open(os.path.join(DUMP, "geom-v3.json")))
    dump = json.load(open(os.path.join(DUMP, "dump-v3.json")))
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(DUMP, "v3.mw.f32"), dtype="<f4",
                   mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(DUMP, "v3.pres.u8"), dtype="u1",
                     mode="r").reshape(nf, nk)
    objs = {o["name"]: o for o in dump["objects"]}
    return meta, geom, objs, mw, pres


def basis(meta, mw, pres, name):
    i = meta["keys"].index(name)
    n = np.linalg.norm(np.asarray(mw[:, i, :, :3], dtype=float), axis=1)
    return n, pres[:, i] > 0


def pairs(objs):
    out = []
    for name, o in objs.items():
        par = o.get("parent") or ""
        if par.startswith("Head | "):
            boat = par[len("Head | "):]
            out.append(("boat " + boat, name, "Shaft | " + boat))
    out += [("speed axis", "Arrowhead", "Spindle | inlay"),
            ("B045 size highlight", "Arrowhead.001", "B045 | Highlight"),
            ("B045 speed highlight", "Arrowhead.014", "B045 | Highlight.002"),
            ("register size", "Size | Arrow", "Size | Rail"),
            ("register history", "History | Arrow", "History | Rail"),
            ("register speed", "Speed | Arrow", "Speed | Rail")]
    return sorted(out)


def completeness(classified, pair_list, named_unpaired):
    """Every classified head/shaft is paired exactly once or named
    unpaired with a verdict; anything else refuses by name.
    classified: {name: cls}; pair_list: pairs() rows."""
    problems = []
    seen = {}
    for label, head, shaft in pair_list:
        for name, want in ((head, "head"), (shaft, "shaft")):
            if classified.get(name) != want:
                problems.append("pair %s member %s classified %s, want %s"
                                % (label, name, classified.get(name), want))
            if name in seen:
                problems.append("member %s paired twice (%s, %s)"
                                % (name, seen[name], label))
            seen[name] = label
            if name in named_unpaired:
                problems.append("member %s both paired and named-unpaired"
                                % name)
    for name, cls in sorted(classified.items()):
        if cls in ("head", "shaft") and name not in seen \
                and name not in named_unpaired:
            problems.append("classified %s %s neither paired nor "
                            "named-unpaired" % (cls, name))
    for name in sorted(named_unpaired):
        if classified.get(name) not in ("head", "shaft"):
            problems.append("named-unpaired %s classified %s, want "
                            "head/shaft" % (name, classified.get(name)))
    return problems


def known_bad():
    cases = [
        # planted old small head: 0.077 long on 0.018 shaft (kit doc)
        ("planted old small head", (0.077, 0.062, 0.018, "ROUND", "ROUND"),
         "FAIL-SMALL-HEAD"),
        # planted flat head in computer space
        ("planted flat head", (0.154, 0.124, 0.018, "FLAT", "ROUND"),
         "FAIL-FLAT-IN-3D"),
        ("planted flat shaft", (0.154, 0.124, 0.018, "ROUND", "FLAT"),
         "FAIL-FLAT-IN-3D"),
        ("planted NaN head", (float("nan"), 0.124, 0.018, "ROUND", "ROUND"),
         "REFUSE-NONFINITE"),
        ("planted needle head base 0.01",
         (0.154, 0.01, 0.018, "ROUND", "ROUND"), "FAIL-NARROW-BASE"),
        # kit reference proportion (doubled map arrow, locked U3 grammar)
        ("kit reference 0.154/0.124/0.018",
         (0.154, 0.124, 0.018, "ROUND", "ROUND"), "PASS"),
    ]
    ok = True
    for label, args, want in cases:
        got = judge(*args)
        print("known-bad %-34s -> %-18s want %s" % (label, got, want))
        ok &= got == want
    # shape plants through shape_class + classify together
    for label, dims, want in [("flat dims", [0.38, 0.34, 0.01], "FLAT"),
                              ("cone dims", [0.124, 0.124, 0.154], "ROUND"),
                              ("NaN dims", [float("nan"), 1, 1], "NONFINITE")]:
        got = shape_class(dims)
        print("known-bad shape %-26s -> %-18s want %s" % (label, got, want))
        ok &= got == want
    for name in ["Arrowhead#2", "arrow_head", "Vector | speedboats",
                 "Shaft | speed_boat", "ARROWHEAD", "Head | canoe#2"]:
        got = classify(name)
        print("known-bad classify %-24s -> %s (refused by name if None)"
              % (name, got))
        ok &= got is None
    # completeness plants through classify + pairs + judge together:
    # an extra classified member must refuse by name, never drop.
    base_pairs = pairs({})
    base_classified = {}
    for _label, head, shaft in base_pairs:
        base_classified[head] = classify(head)
        base_classified[shaft] = classify(shaft)
    clean = completeness(base_classified, base_pairs, {})
    print("known-bad completeness clean set -> problems %s" % clean)
    ok &= clean == []
    for plant in ("Arrowhead.099", "B045 | Highlight.003"):
        cls = classify(plant)
        planted = dict(base_classified); planted[plant] = cls
        probs = completeness(planted, base_pairs, {})
        named = any(plant in p for p in probs)
        print("known-bad extra member %-24s classify %s -> refused "
              "by name %s (%s)" % (plant, cls, named, probs))
        ok &= cls in ("head", "shaft") and named
        # the same member named-unpaired with a verdict is accepted
        probs2 = completeness(planted, base_pairs,
                              {plant: "FAIL-NO-HEAD plant"})
        print("known-bad extra member %-24s named-unpaired -> "
              "problems %s" % (plant, probs2))
        ok &= probs2 == []
    dup = completeness(base_classified,
                       base_pairs + [base_pairs[0]], {})
    print("known-bad duplicate pairing -> problems %s" % dup)
    ok &= any("paired twice" in p for p in dup)
    wrong = completeness(base_classified,
                         [("plant", "Size | Rail", "Size | Arrow")], {})
    print("known-bad swapped head/shaft -> problems %s" % wrong)
    ok &= len(wrong) >= 2
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return ok


def run(out_csv, census_csv):
    meta, geom, objs, mw, pres = load()
    keys = meta["keys"]
    broad = [k for k in keys if BROAD.search(k)]
    rows, refused = [], []
    for k in broad:
        cls = classify(k)
        if cls is None:
            refused.append(k)
            continue
        reason = ""
        if cls == "near-miss":
            reason = next((v for kk, v in NEAR_REASON.items()
                           if k.startswith(kk)), "near-miss")
        rows.append([cls, k, objs.get(k, {}).get("type", "?"), reason])
    if refused:
        print("REFUSED unclassified:", refused)
        return False
    from collections import Counter
    counts = Counter(r[0] for r in rows)
    print("census keys %d broad %d rows %d difference %d"
          % (len(keys), len(broad), len(rows), len(broad) - len(rows)))
    print("census classes", dict(sorted(counts.items())))
    judged = counts.get("head", 0) + counts.get("shaft", 0)
    named_unjudged = len(rows) - judged
    print("census judged %d named_unjudged %d judged+named %d"
          % (judged, named_unjudged, judged + named_unjudged))
    classified = {r[1]: r[0] for r in rows}
    pair_list = pairs(objs)
    problems = completeness(classified, pair_list, NAMED_UNPAIRED)
    print("completeness heads %d shafts %d paired %d named_unpaired %d "
          "problems %d %s"
          % (counts.get("head", 0), counts.get("shaft", 0),
             len(pair_list), len(NAMED_UNPAIRED), len(problems), problems))
    if problems:
        print("REFUSED completeness:", problems)
        return False
    unpaired_rows = []
    for name, verdict in sorted(NAMED_UNPAIRED.items()):
        dims = geom["meshes"][name]["base"]["dims"]
        n, p = basis(meta, mw, pres, name)
        drawn = np.where(p & (n.max(1) > 0.01))[0]
        span = (int(drawn.min()) + 1, int(drawn.max()) + 1)
        unpaired_rows.append([name, objs[name].get("parent", ""),
                              "%.4f" % min(dims), "%.4f" % max(dims),
                              len(drawn), span[0], span[1], verdict])
        print("unpaired %-24s parent %s rod_d %.3f rod_len %.3f "
              "drawn %d span f%d-f%d %s"
              % (name, objs[name].get("parent", ""), min(dims),
                 max(dims), len(drawn), span[0], span[1], verdict))
    with open(os.path.join(os.path.dirname(os.path.abspath(out_csv)),
                           "unpaired.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["name", "parent", "rod_d", "rod_len", "drawn_frames",
                    "span_first", "span_last", "verdict"])
        w.writerows(unpaired_rows)
    with open(census_csv, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["cls", "name", "type", "reason"])
        w.writerows(sorted(rows))
    out = []
    for label, head, shaft in pairs(objs):
        hd = geom["meshes"][head]["base"]["dims"]
        sd = geom["meshes"][shaft]["base"]["dims"]
        ha = int(np.argmax(hd)); head_len = hd[ha]
        head_base = max(d for i, d in enumerate(hd) if i != ha)
        shaft_d = min(sd)
        hs, ss = shape_class(hd), shape_class(sd)
        verdict = judge(head_len, head_base, shaft_d, hs, ss)
        hn, hp = basis(meta, mw, pres, head)
        sn, sp = basis(meta, mw, pres, shaft)
        dia_axis = int(np.argmin(sd))
        grown = hp & sp & (hn.max(1) > 0.5)
        world = (head_len * hn[:, ha]) / (shaft_d * sn[:, dia_axis])
        w = world[grown] if grown.any() else np.array([float("nan")])
        out.append([label, head, shaft, "%.4f" % head_len,
                    "%.4f" % head_base, "%.4f" % shaft_d,
                    "%.2f" % (head_len / shaft_d),
                    "%.2f" % (head_base / head_len), hs, ss,
                    int(grown.sum()), "%.2f" % np.median(w),
                    "%.2f" % w.min(), "%.2f" % w.max(), verdict])
        print("%-24s head %.3f base %.3f shaft %.3f ratio %.2f "
              "base/len %.2f %s/%s world med %.2f min %.2f max %.2f %s"
              % (label, head_len, head_base, shaft_d, head_len / shaft_d,
                 head_base / head_len, hs, ss, np.median(w), w.min(),
                 w.max(), verdict))
    vc = Counter(r[-1] for r in out)
    print("pairs %d verdicts %s" % (len(out), dict(sorted(vc.items()))))
    print("ratio_min %.2f base_per_len %.2f" % (RATIO_MIN, BASE_PER_LEN))
    with open(out_csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["pair", "head", "shaft", "head_len", "head_base",
                    "shaft_d", "ratio", "base_per_len", "head_shape",
                    "shaft_shape", "grown_frames", "world_ratio_med",
                    "world_ratio_min", "world_ratio_max", "verdict"])
        w.writerows(out)
    return True


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if "--known-bad" in sys.argv:
        sys.exit(0 if known_bad() else 1)
    ok = run(os.path.join(here, "pairs.csv"),
             os.path.join(here, "census.csv"))
    sys.exit(0 if ok else 1)
