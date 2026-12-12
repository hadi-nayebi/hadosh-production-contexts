#!/usr/bin/env python3
"""Refuse silent missing collection style sheets (L-312/L-320).
Expected: one bNNN-NNN.style.md per 5-beat collection B001..B110.
Exit 1 listing missing collections; exit 0 when all present."""
import os, sys
base = os.path.join(os.path.dirname(os.path.abspath(__file__)))
missing = []
for start in range(1, 111, 5):
    name = f"b{start:03d}-{start+4:03d}.style.md"
    if not os.path.exists(os.path.join(base, name)):
        missing.append(name)
if missing:
    print("MISSING style sheets:", ", ".join(missing)); sys.exit(1)
print("style sheets: all 22 collections present")
