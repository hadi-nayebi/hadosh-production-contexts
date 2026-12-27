#!/usr/bin/env python3
"""Reviewer synonym census: non-FONT keys with text-synonym names
outside the audit's texty near-miss pattern."""
import json, os, re
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
meta = json.load(open(os.path.join(PROJ, "unit4-build/dump/v3.json")))
keys, types = meta["keys"], meta["types"]
texty = re.compile(r"(?i)\b(ink|print|label|text|sign|cover|letter|word|title)\b")
syn = re.compile(r"(?i)glyph|caption|heading|brass|enamel|dictionary|keyboard|keycap|llm|google|font|typeface|alphabet|character")
outside = [k for k in keys if types[k] != "FONT" and syn.search(k) and not texty.search(k)]
print("synonym non-FONT outside texty count_outside", len(outside))
for k in outside:
    print(" OUTSIDE", types[k], k)
