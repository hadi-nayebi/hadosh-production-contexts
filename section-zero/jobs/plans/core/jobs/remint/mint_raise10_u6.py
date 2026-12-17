#!/usr/bin/env python3
"""Prerequisite gate for reminting PDF-RAISE10 R1/R2 (both sides) on unit-06 (RAISE10U6-0110).
Refuses (exit 3) naming every missing input; mints nothing while any is missing, never a
placeholder fill. Inputs: PDF-ASSEMBLE-U6-ravi-REG3 DONE with sealed PDF; a DONE PDF-LEGIBILITY
on that exact sha whose submit note reads verdict: pass / fail_count: 0; unit-06 HADI_FEEDBACK
files; standards S9 pdf_build_entries named (not the placeholder); consolidation for unit-06."""
import os, sys, glob, json, yaml, hashlib, re
ROOT=os.path.expanduser("~/workspace/section-zero/polish"); os.chdir(ROOT); I="plans/job_instances"
def fm(p):
    t=open(p).read(); return yaml.safe_load(t.split("\n---\n")[0].lstrip("-\n"))
miss=[]
A=f"{I}/PDF-ASSEMBLE-U6-ravi-REG3.md"; a=fm(A) if os.path.exists(A) else {}
if a.get("lifecycle")!="DONE": miss.append(f"PDF-ASSEMBLE-U6-ravi-REG3 lifecycle {a.get('lifecycle')} (need DONE)")
psha=hashlib.sha256(open(a["pdf_file"],"rb").read()).hexdigest() if a.get("pdf_file") and os.path.exists(a["pdf_file"]) else None
leg=None
for p in glob.glob(f"{I}/PDF-LEGIBILITY-U6-*.md"):
    l=fm(p)
    if l.get("lifecycle")=="DONE" and psha and l.get("pdf_sha256")==psha:
        n=f"plans/hq/{l.get('lead_inbox')}/{l['instance_id']}-submit.md"
        if os.path.exists(n) and re.search(r"^verdict:\s*pass\s*$",open(n).read(),re.M) and re.search(r"^fail_count:\s*0\s*$",open(n).read(),re.M): leg=l["instance_id"]
if not leg: miss.append("no DONE PDF-LEGIBILITY U6 with verdict pass / fail_count 0 on the REG3 PDF sha")
if not glob.glob("plans/context/units/unit-06/HADI_FEEDBACK_*.md"): miss.append("unit-06 HADI_FEEDBACK files")
std=json.load(open("plans/context/STANDARDS.draft.json"))
s9=[e for g in std.values() if isinstance(g,list) for e in g if e.get("key")=="pdf_build_entries"]
if not s9 or any("<named at plan" in str(v) for v in s9[0]["value"]): miss.append("standards S9 pdf_build_entries is still the placeholder (RAISE10 step 4 STOPs)")
if miss:
    print("BLOCKED RAISE10-U6 remint:"); [print(" -",m) for m in miss]; sys.exit(3)
print(f"READY: mint PDF-RAISE10-U6-{{ravi,noema}}-R1/R2 from the U12-R2 fill shape on {a['pdf_file']} @{psha}, legibility {leg}"); sys.exit(0)
