#!/usr/bin/env python3
"""Verify UNIT <n> APPROVED PANEL blocks in beat files are verbatim vs desc+narration.
Sparse TARGET panels (no balloons/moves/note) must name absent fields, never invent.
Usage: anchor_check.py <unit-dir> <desc.json> <narration.md> <beat.md>...
Exit 1 naming each defect. CTXREV-0613-1214."""
import json,pathlib,re,sys
def main():
    unit,desc,narr,*beats=sys.argv[1:]
    panels={p["panel"]:p for p in json.loads(pathlib.Path(desc).read_text())["panels"]}
    vn=pathlib.Path(narr).read_text(); defects=[]
    for bf in beats:
        t=pathlib.Path(bf).read_text()
        for m in re.finditer(r"^## UNIT (\d+) APPROVED PANEL P(\d+)\n(.*?)(?=^## UNIT \d+ APPROVED PANEL |\Z)",t,re.M|re.S):
            if m.group(1)!=unit.split('-')[-1].lstrip('0'): continue
            pn,block=int(m.group(2)),m.group(3)
            if pn not in panels: continue
            p=panels[pn]
            for k in ["beat","status","visual","note","moves","target_for"]:
                if k in p and str(p[k]) not in block: defects.append(f"{bf} P{pn}: {k} not verbatim")
            for b in p.get("balloons",[]):
                if b not in block: defects.append(f"{bf} P{pn}: balloon not verbatim: {b[:40]}")
            absent=[k for k in ["balloons","moves","note"] if k not in p or p[k]==[]]
            if absent and "absent in desc" not in block: defects.append(f"{bf} P{pn}: absent fields {absent} not named")
            nm=re.search(rf"^## P{pn}\b.*?(?=^## P\d+|\Z)",vn,re.M|re.S)
            if not nm or nm.group(0).strip() not in block: defects.append(f"{bf} P{pn}: narration paragraph not verbatim")
            if "film today:" not in block: defects.append(f"{bf} P{pn}: no film-today line")
    for d in defects: print("DEFECT",d)
    print(f"anchor_check: {len(defects)} defects")
    return 1 if defects else 0
if __name__=="__main__": sys.exit(main())
