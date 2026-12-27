#!/usr/bin/env python3
"""Reviewer census + unseen plants for U4-TEXT-SPELLING-AUDIT."""
import csv, json, os, re, sys
from collections import Counter
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "work/u4-text-spelling-audit"))
import audit
rows = list(csv.DictReader(open(os.path.join(
    PROJ, "work/u4-text-spelling-audit/texts.csv"))))
print("csv rows", len(rows), "verdicts",
      dict(Counter(r["verdict"] for r in rows)), "classes",
      dict(Counter(r["cls"] for r in rows)))
print("drawn", sum(1 for r in rows if int(r["drawn_frames"]) > 0),
      "never", sum(1 for r in rows if int(r["drawn_frames"]) == 0))
def strip(n):
    return re.sub(r"\.\d+$", "", n)
for cls in ("readout", "axis", "boat", "terminal", "prop", "sign"):
    mism = [(r["object"], r["body"]) for r in rows if r["cls"] == cls
            and strip(r["name_word"]).replace(" ", "").lower()
            != r["body"].replace(" ", "").lower()]
    print(cls, "exact name/body mismatches (.001 stripped)",
          len(mism), mism)
print("title bodies", dict(Counter(
    r["body"] for r in rows if r["cls"] == "title")))
print("vocab", len(audit.VOCAB), sorted(audit.VOCAB))
plants = [
    ("readout wrong digit", "Ink | 6", "7"),
    ("title swapped word", "B001 | Words | enamel", "NUMBERS"),
    ("prop wrong letter", "Print | A", "B"),
    ("cover swapped", "Cover | Dictionary", "ENGLISH"),
    ("sign word order", "B007 | LANGUAGE MODELS", "MODELS LANGUAGE"),
    ("boat spaced", "Ink | HOUSEBOAT", "house boat"),
    ("synonym tag", "Tag | canoe", "canoe"),
    ("synonym heading", "Heading | SPEED", "SPEED"),
    ("synonym glyph", "Glyph | canoe", "canoe"),
    ("single-letter title", "B002 | English | enamel", "X"),
    ("readout circa", "Ink | c. 2026", "c. 2026"),
    ("readout digit list", "Ink | 1, 2, 3…", "1, 2, 3…"),
]
for label, name, body in plants:
    cls, nw = audit.classify(name, body)
    v, bad = audit.judge(cls, nw, body)
    print("PLANT", label, repr(name), repr(body), "class", cls,
          "verdict", v, ";".join(bad))
meta = json.load(open(os.path.join(PROJ, "unit4-build/dump/v3.json")))
keys, types = meta["keys"], meta["types"]
font = [k for k in keys if types[k] == "FONT"]
print("FONT keys", len(font), "csv objects match",
      sorted(font) == sorted(r["object"] for r in rows))
syn = re.compile(r"(?i)\b(glyph|type|font|name)\b")
outside = [k for k in keys if types[k] != "FONT" and syn.search(k)]
print("synonym glyph/type/font/name non-FONT count_outside",
      len(outside), outside[:10])
