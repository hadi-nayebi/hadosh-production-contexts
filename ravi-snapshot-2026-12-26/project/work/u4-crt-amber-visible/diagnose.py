#!/usr/bin/env python3
"""U4-CRT-AMBER-VISIBLE diagnosis from built dumps (no Blender).
Cause candidates: amber span/scale/colour, occluder presence v3 vs GEN."""
import json, numpy as np, os
PROJ=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def dump(d,pre):
 g=json.load(open(os.path.join(PROJ,d,pre+'.json'))); k=g['keys']; n=g['n_frames']
 P=np.fromfile(os.path.join(PROJ,d,pre+'.pres.u8'),dtype=np.uint8).reshape(n,-1)
 mw=np.fromfile(os.path.join(PROJ,d,pre+'.mw.f32'),dtype=np.float32).reshape(n,len(k),12)
 return k,P,mw
kv,Pv,_=dump('unit4-build/dump','v3')
kg,Pg,mwg=dump('unit4-build/dump-gen-whole','gen')
def runs(col):
 r=[];s=None
 for f,v in enumerate(col,1):
  if v and s is None:s=f
  if not v and s is not None:r.append([s,f-1]);s=None
 if s:r.append([s,len(col)])
 return r
amber='Amber \u2022 CRT phosphor'
print('amber GEN drawn runs',runs(Pg[:,kg.index(amber)]))
for f in (1950,1962):
 m=mwg[f-1,kg.index(amber)]; cam=mwg[f-1,kg.index('Camera | Wide \u2192 Tray#2')]
 print(f'amber f{f} loc',np.round(m[[3,7,11]],4).tolist(),'scale_diag',np.round(m[[0,5,10]],5).tolist(),
       'cam_dist',round(float(np.linalg.norm(cam[[3,7,11]]-m[[3,7,11]])),4))
tail=[]
for n in kv:
 if n in kg:
  ra,rb=runs(Pv[:,kv.index(n)]),runs(Pg[:,kg.index(n)])
  if ra and ra[-1][1]==1949 and rb and rb[-1][1]==1962: tail.append(n)
print('occluder candidates v3 ends 1949 GEN to 1962 count',len(tail))
for n in tail: print(' ',n,'v3',runs(Pv[:,kv.index(n)]),'GEN',runs(Pg[:,kg.index(n)]))
lay=json.load(open(os.path.join(PROJ,'unit4-build/spec/layout.json')))['objects']
for n in tail: print(' layout',n,'group',lay[n]['group'],'hide_render',lay[n]['hide_render'],'mat',lay[n]['materials'])
hide=json.load(open(os.path.join(PROJ,'unit4-build/spec/u4-hide-render.json')))
print('hide-spec rows for occluders',[n for n in tail if n in hide['objects']],
      'always_visible',[n for n in tail if n in hide['always_visible']])
print('interior GEN runs',runs(Pg[:,kg.index('B048 | Interior')]),
      'phosphor GEN runs',runs(Pg[:,kg.index('B048 | Phosphor')]))
