# v134 planted: adjective "closed copy" must not close a flag; state forms must
import re, pathlib
D=pathlib.Path(__file__).parent; c=(D/"collect.py").read_text()
assert int(__import__("re").search(r"VERSION = (\d+)",c).group(1))>=134 and "closed copy" in c
pat=r'(?<![a-z])closed(?=\s*(?:\(|:|\d|by\b|—|-|$))'
assert not re.search(pat," moved 17:27 deduped (closed copy kept), check 17:55 stands")
assert re.search(pat," terminal action — closed (row 7094)")
assert re.search(pat," closed 17:27 by moved number")
assert re.search(pat," closed by moved number")
print("test_v134 PASS")
sup=re.compile(r'supersedes\s+(?:dash-flag-20261213-1655-4|1655)\b')
assert not sup.search("supersedes 485fa1b, staged")
assert sup.search("supersedes 1655 promo")
assert sup.search("supersedes dash-flag-20261213-1655-4")
print("test_v134 supersede PASS")
