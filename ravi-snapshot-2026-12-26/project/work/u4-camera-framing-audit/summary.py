#!/usr/bin/env python3
"""Story-group summary derived from objects.csv (audit.py --u4 output).
Groups are name patterns; every judged object also stays in the CSV,
so a group here never hides a row there."""
import csv, re
from collections import Counter, defaultdict

rows = list(csv.DictReader(open(
    "work/u4-camera-framing-audit/objects.csv")))
judged = [r for r in rows if r["status"] == "judged"]
fonts = [r for r in rows if r["status"].startswith("unjudged-font")]

def first_out(r):
    m = re.search(r"f(\d+)", r["out_frames"] or "")
    return int(m.group(1)) if m else None

print("judged OUT from f1: %d"
      % sum(1 for r in judged if first_out(r) == 1))
rim = [r for r in judged if r["object"].startswith("Rim | ")
       and r["object"] != "Rim | slip"]
print("boat cards Rim (excl slip) first OUT frames: %s"
      % sorted(first_out(r) for r in rim))
clear = [r for r in judged if not (r["out_frames"] or r["tight_frames"]
                                   or r["partial_frames"]
                                   or r["behind_frames"])]
print("judged %d, never out/tight/partial/behind %d"
      % (len(judged), len(clear)))
for label, lo, hi in (("f1-680 (chunk C1)", 1, 680),
                      ("f681-1298 (C2)", 681, 1298),
                      ("f1299-1846 (C3 pre-B048)", 1299, 1846),
                      ("f1847-1962 (B048 end rush)", 1847, 1962)):
    sel = [r for r in judged
           if first_out(r) is not None and lo <= first_out(r) <= hi]
    print("first OUT in %s: %d objects" % (label, len(sel)))

GROUPS = [
    ("boat cards Rim", r"^Rim \| "),
    ("boat heads Head", r"^Head \| "),
    ("boat pins Map pin", r"^Map pin \| "),
    ("glaze Glaze", r"^Glaze \| "),
    ("grid/axis", r"(?i)grid|axis|spindle|principal measure|pivot"),
    ("speed grid lines B037 Parallel", r"^B037 \| Parallel"),
    ("shutter", r"^Shutter"),
    ("register B045", r"^B045|register|Indicator"),
    ("photo/viewfinder B040", r"^B040|viewfinder|Photo"),
    ("leaders/threads", r"(?i)leader|tether|thread"),
    ("arrows", r"(?i)arrow"),
    ("tags Tag", r"^Tag \| "),
    ("models Model/Fleet", r"^(Model|Fleet) \| "),
]
for name, pat in GROUPS:
    sel = [r for r in judged if re.search(pat, r["object"])]
    if not sel:
        print("%s: 0 judged" % name); continue
    out = [r for r in sel if r["out_frames"]]
    tight = [r for r in sel if r["tight_frames"] and not r["out_frames"]]
    part = [r for r in sel if r["partial_frames"]]
    worst = min(sel, key=lambda r: float(r["worst_margin_px"]))
    print("%s: judged %d, out %d, tight-only %d, partial %d, "
          "worst %.1f px f%s %s"
          % (name, len(sel), len(out), len(tight), len(part),
             float(worst["worst_margin_px"]), worst["worst_frame"],
             worst["object"]))
    for r in sorted(out, key=lambda r: float(r["worst_margin_px"]))[:6]:
        print("    OUT %.1f px f%s %s out %s"
              % (float(r["worst_margin_px"]), r["worst_frame"],
                 r["object"], r["out_frames"]))

# judged objects out before the B048 end rush, worst first, top 25
early = [r for r in judged if first_out(r) is not None
         and first_out(r) < 1847]
print("judged objects first OUT before f1847: %d" % len(early))
for r in sorted(early, key=lambda r: float(r["worst_margin_px"]))[:25]:
    print("  %.1f px f%s %s %s out %s"
          % (float(r["worst_margin_px"]), r["worst_frame"],
             r["worst_beat"], r["object"], r["out_frames"]))
# tight-only (never out) worst margins: settled framing risk
tight_only = [r for r in judged if r["tight_frames"]
              and not r["out_frames"] and not r["partial_frames"]]
print("tight-only objects %d; smallest worst margins:" % len(tight_only))
for r in sorted(tight_only,
                key=lambda r: float(r["worst_margin_px"]))[:15]:
    print("  %.1f px f%s %s %s tight %s"
          % (float(r["worst_margin_px"]), r["worst_frame"],
             r["worst_beat"], r["object"], r["tight_frames"]))
print("FONT unjudged %d; origin worst margin <0: %d; "
      "origin behind camera spans: %d"
      % (len(fonts),
         sum(1 for r in fonts if r["origin_worst_margin_px"]
             and float(r["origin_worst_margin_px"]) < 0),
         sum(1 for r in fonts if r["behind_frames"])))
fgroups = Counter()
for r in fonts:
    if r["origin_worst_margin_px"] and \
            float(r["origin_worst_margin_px"]) < 0:
        fgroups[r["object"].split(" | ")[0]] += 1
print("FONT origin-out by prefix:", dict(fgroups.most_common(12)))
