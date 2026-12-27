import json
a=json.load(open('photo02fix/sig-before.json')); b=json.load(open('photo02fix/sig-after.json'))
F0,F1=538,706
res=dict(curves_before=len(a),curves_after=len(b),missing_curves=[k for k in a if k not in b],new_curves=[k for k in b if k not in a])
time_removed=0; outside_changed=[]; added_outside=0; added_in=0; curves_touched=set(); value_in_changed=0
for k,ka in a.items():
    kb=b.get(k); 
    if kb is None: continue
    ta={x for x,_ in ka}; tb={x for x,_ in kb}
    if ta-tb: time_removed+=len(ta-tb)
    for x in tb-ta:
        if F0<=x<=F1: added_in+=1; curves_touched.add(k)
        else: added_outside+=1
    da=dict(map(tuple,ka)); db=dict(map(tuple,kb))
    for x,y in da.items():
        if x in db and abs(db[x]-y)>1e-6:
            if F0<=x<=F1: value_in_changed+=1; curves_touched.add(k)
            else: outside_changed.append((k,x,y,db[x]))
res.update(key_times_removed=time_removed,keys_added_outside_window=added_outside,keys_added_in_window=added_in,values_changed_in_window=value_in_changed,values_changed_outside_window=len(outside_changed),outside_examples=outside_changed[:8],curves_touched=len(curves_touched),curve_kinds=sorted({k.split('|')[-1] for k in curves_touched}))
json.dump(res,open('photo02fix/sig-compare.json','w'),indent=1); print(json.dumps(res,indent=1)[:3000])
