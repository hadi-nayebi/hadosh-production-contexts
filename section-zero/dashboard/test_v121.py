# planted: REF ok=0 key=value + redo rows + done/total=ok/rows (v121)
import os, tempfile, shutil
from unit_pipeline import build
root=tempfile.mkdtemp()
os.makedirs(f"{root}/jobs/ctx"); os.makedirs(f"{root}/context/units/unit-02"); os.makedirs(f"{root}/context/units/unit-03")
def row(n,jid,status):
    open(f"{root}/jobs/ctx/{n}.md","w").write(f"---\nid: {jid}\nstatus: {status}\n---\n")
row(1,"REF-U02","superseded"); row(2,"REF-U02-0843","done"); row(3,"REF-U03","done"); row(4,"REF-U03-R","claimed")
open(f"{root}/context/units/unit-02/REF.md","w").write("# REF-U02 totals: rows=13 words=259 ok=0 missing_rows=9 mismatch_rows=4 status=done-unreviewed\n")
open(f"{root}/context/units/unit-03/REF.md","w").write("# REF-U03 totals: rows=17 ok=0 missing_rows=11 mismatch_rows=6 status=done-unreviewed\n")
up=build(root, {"total":195,"hinge_parts":[],"units":[]})
u2,u3=up["units"][1]["REF"],up["units"][2]["REF"]
assert (u2["stage"],u2["pct"],u2["done"],u2["total"],u2["job_done"],u2["job_total"])==("REF ok 0/13",0,0,13,1,1), u2
assert (u3["stage"],u3["pct"],u3["done"],u3["total"],u3["job_total"])==("REF ok 0/17",0,0,17,2), u3
assert "REF-U03-R" in [r["id"] for r in u3["rows"]], u3
shutil.rmtree(root)
src=open("collect.py").read(); assert "VERSION = 121" in src
print("test_v121 PASS")
src=open("collect.py").read(); assert "panel_stale" in src and "isinstance(p.get('stale'), dict)" in src
print("test_v121 stale-dict PASS")
