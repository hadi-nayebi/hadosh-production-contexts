"""REV-U4-GEN-INPUTS census: every decision row whose apply text names a retime / edit-list entry,
classified against the 1908-basis edit list already baked into the 1962 basis (work/u4-retime-frame-map).
Prints rows naming an edit and how many are outside {new 1962-basis edit} (i.e. old-basis, double-apply risk)."""
import json, re, sys
rows = json.load(open('unit4-build/gen-inputs-decisions.json'))
rows = rows['items'] if isinstance(rows, dict) else rows
OLD = {(318,10),(655,-27),(760,8),(769,6),(1160,9),(1272,-9),(1272,-8),(1514,17),(1685,28),(1785,20)}
pat = re.compile(r'(?:retime[^.]*?|edit[^.]*?)(?:frame |f|~f)(\d{2,4})\s*\(?([+\-−]\d+)?', re.I)
def scan(text):
    out=[]
    for m in pat.finditer(text or ''):
        f=int(m.group(1)); d=m.group(2); d=int(d.replace('−','-')) if d else None
        out.append((f,d))
    return out
outside=0
for r in rows:
    a=r.get('apply','') if isinstance(r,dict) else ''
    if not re.search(r'retime|edit list', a, re.I): continue
    hits=scan(a)
    for f,d in hits:
        old = (f,d) in OLD or (d is None and any(f==o[0] or abs(f-o[0])<=3 for o in OLD))
        if old: outside+=1
        print(r.get('id'), f, d, 'OLD-BASIS-OR-AMBIGUOUS' if old else 'new-1962', '|', a[:90])
print('count_outside', outside)
