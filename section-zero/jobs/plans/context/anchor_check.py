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
        seen=set()
        for m in re.finditer(r"^## UNIT (\d+) APPROVED PANEL P(\d+)\n(.*?)(?=^## UNIT \d+ APPROVED PANEL |\Z)",t,re.M|re.S):
            if m.group(1)!=unit.split('-')[-1].lstrip('0'): continue
            pn,block=int(m.group(2)),m.group(3)
            if pn in seen: defects.append(f"{bf} P{pn}: duplicate APPROVED PANEL block (concurrent anchor race, CTXREV-0813)")
            seen.add(pn)
            if pn not in panels: continue
            p=panels[pn]
            for k in ["beat","status","visual","note","moves","target_for"]:
                if k in p and str(p[k]) not in block: defects.append(f"{bf} P{pn}: {k} not verbatim")
            for b in p.get("balloons",[]):
                if b not in block: defects.append(f"{bf} P{pn}: balloon not verbatim: {b[:40]}")
            absent=[k for k in ["balloons","moves","note"] if k not in p]
            unnamed=[k for k in absent if f"- {k}: (absent in desc" not in block]  # per-field literal (L-766; old "(no k field" form passed checker but failed review, CTXREV-0913)
            if unnamed: defects.append(f"{bf} P{pn}: absent fields {unnamed} not named")
            nm=re.search(rf"^## P{pn}\b.*?(?=^## P\d+|^# |\Z)",vn,re.M|re.S)  # last panel: stop at # WHY IT WORKS tail (TLDR-0842)
            if not nm or nm.group(0).strip() not in block: defects.append(f"{bf} P{pn}: narration paragraph not verbatim")
            ft=re.search(r"film today:.*",block)
            if not ft: defects.append(f"{bf} P{pn}: no film-today line")
            elif not re.search(r"\b\d{4,6}\b",ft.group(0)): defects.append(f"{bf} P{pn}: film-today names no owning row number (CTXREV-0713)")
    for d in defects: print("DEFECT",d)
    print(f"anchor_check: {len(defects)} defects")
    return 1 if defects else 0
def _test():
    import tempfile,os
    d=tempfile.mkdtemp()
    pathlib.Path(d,"desc.json").write_text(json.dumps({"panels":[{"panel":1,"beat":"B001","status":"TARGET","balloons":[]}]}))
    pathlib.Path(d,"narr.md").write_text("## P1 x\nhello\n")
    bad=pathlib.Path(d,"B001.md"); bad.write_text("## UNIT 5 APPROVED PANEL P1\n- beat: B001\n- status: TARGET\n- balloons: (absent in desc panel 1 — no balloons field)\n- moves: (absent in desc panel 1 — no moves field)\n- note: (absent in desc panel 1 — no note field)\n- film today: not yet in film, owner TBD\n## P1 x\nhello\n")
    sys.argv=["anchor_check","unit-05",d+"/desc.json",d+"/narr.md",str(bad)]
    assert main()==1, "planted no-owning-row must fail"
    bad.write_text(bad.read_text().replace("owner TBD","owning row 30105"))
    assert main()==0, "owning row named must pass"
    bad.write_text(bad.read_text()+bad.read_text())
    assert main()==1, "planted duplicate panel block must fail"
    pathlib.Path(d,"desc.json").write_text(json.dumps({"panels":[{"panel":2,"beat":"B001","status":"TARGET","balloons":[]}]}))
    pathlib.Path(d,"narr.md").write_text("## P2 x\nhello\n")
    bad.write_text("## UNIT 5 APPROVED PANEL P2\n- beat: B001\n- status: TARGET\n- balloons: []\n- moves: (absent in desc_v7.json panel 2 — no moves field)\n- note: (absent in desc_v7.json panel 2 — no note field)\n- film today: TARGET, owning row 30105\n## P2 x\nhello\n")
    assert main()==0, "empty balloons verbatim + per-field absent naming must pass (CTXREV-0843)"
    bad.write_text(bad.read_text().replace("- moves: (absent in desc_v7.json panel 2 — no moves field)\n","- moves: (no moves field in desc_v7 panel 2)\n"))
    assert main()==1, "old (no-field) form must fail per-field literal (L-766 CTXREV-0913)"
    bad.write_text(bad.read_text().replace("- moves: (no moves field in desc_v7 panel 2)\n",""))
    assert main()==1, "unnamed absent moves must fail"
    pathlib.Path(d,"narr.md").write_text("## P2 x\nhello\n\n# WHY IT WORKS\nunit prose not part of panel\n")
    bad.write_text("## UNIT 5 APPROVED PANEL P2\n- beat: B001\n- status: TARGET\n- balloons: []\n- moves: (absent in desc_v7.json panel 2 — no moves field)\n- note: (absent in desc_v7.json panel 2 — no note field)\n- film today: TARGET, owning row 30105\n## P2 x\nhello\n")
    assert main()==0, "last panel must not swallow # WHY tail (TLDR-0842)"
    print("anchor_check --test PASS (planted no-owning-row exit1, named exit0, duplicate exit1, empty-list/per-field-absent CTXREV-0843, old-form-refused CTXREV-0913, last-panel WHY-tail TLDR-0842)")
if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="--test": _test()
    elif len(sys.argv)<5 or sys.argv[1] in ("-h","--help"):
        print(__doc__.strip()); sys.exit(0 if len(sys.argv)>1 and sys.argv[1] in ("-h","--help") else 2)
    else: sys.exit(main())
