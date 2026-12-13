# v130 planted: >1MB frag blob fallback, continue-not-break, mmss sign, SKEL U01-03
import pathlib
D=pathlib.Path(__file__).parent; s=(D/"collect.py").read_text()
assert "VERSION = 130" in s and "/git/blobs/" in s and "frag_err[fn_] = st_; continue" in s
assert "if x < 0: return '-' + mmss(-x)" in s
def mmss(x):
    if x is None: return None
    if x < 0: return '-' + mmss(-x)
    return ('%d:%04.1f' % (int(x)//60, x % 60)) if abs(x-round(x))>0.05 else '%d:%02d' % (int(x)//60, int(x)%60)
assert mmss(-15.1)=="-0:15.1" and mmss(1214.9)=="20:14.9"
u=(D/"unit_pipeline.py").read_text(); assert "_bfrags" in u
import sys; sys.path.insert(0,str(D)); import unit_pipeline as UP
frags=["b001-005.json","b006-010.json","b011-015.json","b016-020.json","b021-025.json","b026-030.json","b031-035.json","unit-04.json"]
for n in (1,2,3,4):
    cell=UP._skel_cell({"SKEL-U":[],"TX":[]},n,frags); assert cell["stage"]=="audio live", (n,cell)
cell=UP._skel_cell({"SKEL-U":[],"TX":[]},3,frags[:-3]); assert cell["stage"]!="audio live"
print("test_v130 PASS")

assert "_raw_units" in (D/"tree.py").read_text()
