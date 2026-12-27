import json
V=json.load(open('unit4-ravi-v1/review/dump_v1.json')); C=json.load(open('unit4-ravi-v1/review/dump_c16.json'))
def P(d,f,n):
 x=d['probes'].get(str(f),{}).get(n); return x['scale'][0] if x else None
def L(d,f,n):
 x=d['probes'].get(str(f),{}).get(n); return x['loc'] if x else None
out={}
out['texts_equal']=V['texts']==C['texts']; out['text_count']=len(V['texts'])
# C1
words=[o for o in V['objects'] if o.startswith('Word |')]
out['c1']={n:dict(shrink=[P(V,f,n) for f in (1,3,16,17)],grow={str(f):P(V,f,n) for f in (563,564,578,579,593,594,608,609,623)}) for n in words}
out['leaders']={n:{str(f):P(V,f,n) for f in (563,564,578,579,593,594,608,609,623,627)} for n in V['objects'] if 'Fine leader' in n}
# leader key lists (houseboat/speedboat appearance)
def keys(d,name,path='scale',idx=0):
 for kind,n,p,i,ks in d['curves']:
  if n==name and p==path and i==idx:return ks
 return None
out['leader_keys']={n:keys(V,n) for n in out['leaders']}
out['word_keys']={n:keys(V,n) for n in words}
# C2 third slot
out['c2']={n:{str(f):P(V,f,n) for f in (9,19,20,29,233,234,239,360,361,368)} for n in ['Coordinates | ink.001','Third slot | ,','Third slot | 0','Third slot | 3','Third slot | 4','Ink | ]']}
out['c2_loc']={n:{str(f):L(V,f,n) for f in (9,29)} for n in ['Coordinates | ink.001','Ink | ]']}
out['c2_keys']={n:keys(V,n) for n in ['Third slot | ,','Third slot | 0','Third slot | 3','Third slot | 4']}
# C4
b040=[o for o in V['objects'] if 'B040' in o]
out['c4']={n:{str(f):P(V,f,n) for f in (684,691,705,706,707,711,712,717,718,729,781,795)} for n in b040}
out['c4_loc']={n:{str(f):L(V,f,n) for f in (691,706,707,711,712,717,718)} for n in b040}
out['c4_keys']={n:keys(V,n) for n in b040}
# C6 material
out['c6']={f:{k:val for k,val in V['material_colors'][f].items() if 'glow C6' in k} for f in ('1062','1063','1067','1069','1075')}
out['c6_base']={f:{k:val for k,val in C['material_colors'][f].items() if 'houseboat' in k or 'cutter' in k} for f in ('1062','1067')}
# C7 selected
sel=[o for o in V['objects'] if o.startswith('B045') or o=='B044 | Home']
out['c7']={n:{str(f):P(V,f,n) for f in (1329,1337,1354,1363,1373,1374,1402,1419,1425,1426,1437,1453,1454,1462,1471,1478,1479,1480,1490,1498,1501,1512,1515)} for n in sel}
out['c7_home_loc']={str(f):L(V,f,'B044 | Home') for f in (1329,1337,1354,1363,1437,1453,1454,1478)}
out['c7_glow']={f:{k:val for k,val in V['material_colors'][f].items() if k in ('Speed grid | size|Glow','Speed grid | history|Glow','Speed grid | speed|Glow')} for f in ('1337','1374','1402','1426','1454','1480')}
# C3 exit key spans: scale curves where value drops to <=1e-4; list spans ending in relevant windows
spans=[]
for kind,n,p,i,ks in V['curves']:
 if kind!='object' or p!='scale' or i!=0:continue
 for (f1,y1),(f2,y2) in zip(ks,ks[1:]):
  if y1>0.01 and y2<=1e-4 and f2-f1<=40:
   spans.append([n,f1,f2,f2-f1,y1])
out['exit_spans']=sorted(spans,key=lambda x:(x[2],x[0]))
# changed curves count
def cmap(d):return {(k,n,p,i):tuple(map(tuple,ks)) for k,n,p,i,ks in d['curves']}
a,b=cmap(C),cmap(V)
out['curves_changed']=sum(1 for k in set(a)|set(b) if a.get(k)!=b.get(k))
out['curves_added']=[list(k) for k in sorted(set(b)-set(a))]
out['curves_removed_count']=len(set(a)-set(b))
json.dump(out,open('unit4-ravi-v1/review/curves.json','w'),indent=1)
print(json.dumps({k:out[k] for k in ('texts_equal','text_count','c2','c6','c7_glow','curves_changed','curves_removed_count')},indent=1))
print('C4',json.dumps(out['c4'],indent=1))
print('exit spans by duration', {d:sum(1 for s in spans if s[3]==d) for d in sorted(set(s[3] for s in spans))})
print('non14 exits', [s for s in spans if s[3]!=14])
