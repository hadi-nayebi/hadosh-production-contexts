#!/usr/bin/env python3
"""Hostile probe: known-bads must refuse / fail anchors by name."""
edits = [(318,10),(655,-27),(760,8),(769,6),(1160,9),(1272,-9),(1272,-8),(1514,17),(1685,28),(1785,20)]
def new(f, ed=edits): return f + sum(d for ef, d in ed if ef < f)
fails = []
# 1 verbatim copy (known-bad): B040 word 711 vs measured onset 694
if abs(711 - 694) <= 2: fails.append("verbatim anchor passed")
else: print("verbatim copy refused by anchor: 711 vs 694")
# 2 one edit dropped: sum != 54, end frame != 1962
ed = edits[:-1]
if sum(d for _, d in ed) == 54 or new(1908, ed) == 1962: fails.append("dropped edit passed")
else: print("dropped edit refused: sum", sum(d for _, d in ed), "end", new(1908, ed))
# 3 edit sign flipped
ed = [(f, -d if f == 655 else d) for f, d in edits]
if abs(new(711, ed) - 694) <= 2: fails.append("sign flip passed")
else: print("sign flip refused by anchor:", new(711, ed), "vs 694")
# 4 boundary: frame at edit point itself does not shift by that edit
if new(318) != 318 or new(319) != 329: fails.append("boundary wrong")
else: print("boundary ok: 318->318, 319->329")
print("PROBE", "FAIL " + str(fails) if fails else "PASS 4/4")
raise SystemExit(1 if fails else 0)
