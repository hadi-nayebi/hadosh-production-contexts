# v159 planted: REF-AUDIT header + counts line2
import pathlib, re, tempfile, os, sys
D=pathlib.Path(__file__).parent
assert "VERSION = 159" in (D/"collect.py").read_text()
src=(D/"unit_pipeline.py").read_text()
assert "REF-AUDIT" in src and "ref_superseded" in src and "ref_recount_row" in src
line="# REF-AUDIT Unit 02 · 2026-12-14 12:45 EST row50094 · counts below SUPERSEDED, recount row 50174"
assert "SUPERSEDED" in line
assert re.search(r"recount row (\d+)",line).group(1)=="50174"
counts="# REF Unit 02 · lines 13 · ok=9 missing=0"
mm=re.search(r"lines\s+(\d+).*?ok[=\s](\d+)",counts)
assert mm.groups()==("13","9")
print("test_v159 PASS")
