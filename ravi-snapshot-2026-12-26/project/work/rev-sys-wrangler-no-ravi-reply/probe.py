import os,sys
OPS=os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
W=os.path.expanduser("~/workspace/projects/section-zero-blender/work/sys-wrangler-no-ravi-reply")
p=open(os.path.join(W,"prompt.txt")).read().strip()
hooks=open(os.path.join(OPS,"roles/HOOKS.md")).read()
wp=hooks.split("### section-zero-render-wrangler",1)[1].split("### section-zero-standards-auditor",1)[0]
def ok(x): return 'Never write a "RAVI →" reply' in x and "replies under it" not in x and "End your report after the Verified line" in x
cases=[
 ("live-copy prompt passes", ok(p)),
 ("HOOKS carries prompt verbatim", p in wp),
 ("plant: prohibition removed fails", not ok(p.replace('Never write a "RAVI →" reply','Write the reply'))),
 ("plant: replies-under-it re-added fails", not ok(p+' Ravi replies under it with five parts.')),
 ("plant: end-after-verified removed fails", not ok(p.replace('End your report after the Verified line.',''))),
 ("prompt names ONLY 3 report lines", 'Your report is ONLY the WRANGLER line, the ORDERS line, and one "Verified:" evidence line.' in p),
 ("no five-parts instruction", 'five parts' not in p),
]
for n,v in cases: print(("PASS " if v else "FAIL ")+n)
print(f"{sum(v for _,v in cases)}/{len(cases)} PASS")
sys.exit(0 if all(v for _,v in cases) else 1)
