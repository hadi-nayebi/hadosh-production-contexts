#!/usr/bin/env python3
"""3D data/space readability census (topic 10). Reads live b036-040 space3d prims:
arrow/axis/leader widths (px at 1280x720; phone scale 412/1280=0.322), ray+chip
counts, camera eye distance range, FOV presence. Usage: space3d_census.py [BEAT]"""
import json,math,os,sys,collections
BASE=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..",".."))
d=json.load(open(os.path.join(BASE,"pipeline/wt/system/scenes/section-zero/b036-040.json")))
prims=[]
def walk(o):
 if isinstance(o,dict):
  if 'prims' in o: prims.extend(o['prims'])
  for v in o.values(): walk(v)
 elif isinstance(o,list):
  for x in o: walk(x)
walk(d)
print(collections.Counter(p.get('kind') for p in prims))
for name,pred in [('rays',lambda p:p.get('kind')=='arrow' and p.get('id','').startswith('ray-') and 'halo' not in p.get('id','')),
 ('axes',lambda p:'axis' in p.get('id','')),('leaders',lambda p:p.get('id','').startswith('leader-')),
 ('vec lines',lambda p:p.get('id','').startswith('vec-') and p.get('kind')=='line')]:
 sel=[p for p in prims if pred(p)]; w=[p.get('width') for p in sel]
 print(f"{name}: n={len(sel)} widths={sorted(set(w))} phone_px={[round(x*0.322,2) for x in sorted(set(w)) if x]}")
print('chips/sprites:',sum(1 for p in prims if p.get('kind')=='sprite'))
sp=d['spaces']['b036']; eye=sp['camera']['tracks']['eye']['keys']
print('camera eye keys',len(eye),'dist',round(min(math.dist(k[1],[0,0,0]) for k in eye),1),'-',round(max(math.dist(k[1],[0,0,0]) for k in eye),1),'fov in JSON:', 'fov' in str(sp['camera'])[:2000])
