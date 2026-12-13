import json,numpy as np
from PIL import Image
from collections import defaultdict
rows=json.load(open('ident_rows.json')); L=json.load(open('ident/live.json'))['sha']; C=json.load(open('ident/cand.json'))['sha']
res=[]
for i,r in enumerate(rows):
    same=L[i]==C[i]; px=mx=0
    if not same:
        a=np.asarray(Image.open(f'ident/live/{i:04d}.png').convert('RGB'),np.int16); b=np.asarray(Image.open(f'ident/cand/{i:04d}.png').convert('RGB'),np.int16)
        d=np.abs(a-b).max(2); px=int((d>0).sum()); mx=int(d.max())
    res.append({**r,'identical':same,'diff_px':px,'max_d':mx})
json.dump(res,open('ident/result.json','w'),indent=0)
g=defaultdict(list)
for x in res: g[x['beat']].append(x)
for b,xs in g.items(): print(b, sum(x['identical'] for x in xs),'/',len(xs), [(x['live'],x['cand'],x['diff_px'],x['max_d']) for x in xs if not x['identical']])
print('TOTAL', sum(x['identical'] for x in res),'/',len(res))
