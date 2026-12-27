import csv, collections, sys
sys.path.insert(0,'.')
from rationale_data import D
inv=list(csv.DictReader(open('inventory.csv')))
assert len(inv)==73 and all(r['ID'] in D for r in inv), 'missing'
rows=[]
for r in inv:
    reason,src,crit,v=D[r['ID']]
    named = 'Yes' if ('V2#' in src or 'V3#' in src) else 'No'
    rows.append(dict(ID=r['ID'],Time=r['Start time'],Frames=f"{r['Start frame']}-{r['End frame']}",What=r['What happens'],Reason=reason,Source=src,Critique=crit,Verdict=v,**{'Named in a change log':named}))
with open('rationale.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
c=collections.Counter(r['Verdict'] for r in rows)
print(c, sum(r['Named in a change log']=='Yes' for r in rows))
