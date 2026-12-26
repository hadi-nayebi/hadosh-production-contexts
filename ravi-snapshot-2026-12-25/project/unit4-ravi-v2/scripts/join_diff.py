# Diff Unit 4 f1 vs Unit 3 last frame in card/readout regions regenerated from
# unit3-ravi-v3/handoff/u3-f4084-cards.json (checks/v3-join-regions.json, rim boxes +6 px pad).
# python3 join_diff.py U3.png U4.png OUT.json
import sys, json, numpy as np
from PIL import Image
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int); b=np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(int)
d=np.abs(a-b).mean(2)
R={}
for k,(x0,y0,x1,y1) in json.load(open('checks/v3-join-regions.json')).items():
    R[k]=(max(0,int(x0)-6),max(0,int(y0)-6),min(1280,int(x1)+7),min(720,int(y1)+7))
out={k:round(float(d[y0:y1,x0:x1].mean()),2) for k,(x0,y0,x1,y1) in R.items()}
out['_whole']=round(float(d.mean()),2)
ys,xs=np.where(d>40); g={}
for y,x in zip(ys,xs): g[(x//40*40,y//40*40)]=g.get((x//40*40,y//40*40),0)+1
out["_hot"]=sorted(((int(v),[int(k[0]),int(k[1])]) for k,v in g.items()),reverse=True)[:8]
json.dump(out,open(sys.argv[3],'w'),indent=1); print(json.dumps(out))
