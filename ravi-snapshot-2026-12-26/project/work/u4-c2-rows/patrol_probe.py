import sys,json,numpy as np
sys.path.insert(0,'work/u4-c1-rows-a'); import rows_a_lib as L
m,mw,pres,ch=L.dump()
g=L.J('unit4-build/dump/geom-v3.json')['meshes']
keys=m['keys']
pins=[n for n in keys if n.startswith('Map pin | ')]
heads=[n for n in keys if n.startswith('Head | ') or n.startswith('Arrowhead')]
model='Fleet | Cutter'
print('geom model', g.get(model,{}).get('evaluated'))
def corners(n,f):
  e=g[n]['evaluated']; lo,hi=np.array(e['bbox_min']),np.array(e['bbox_max'])
  C=np.array([[x,y,z] for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])])
  M=L.m4(mw[f-1,L.obj(m,n)]); return C@M[:3,:3].T+M[:3,3]
worst=(1e9,None,None)
for f in range(983,1290,1):
  i=L.obj(m,model)
  if not pres[f-1,i]: continue
  ci,lens,sens=L.camera(m,mw,ch,f)
  P,_=L.project(ci,lens,sens,corners(model,f)); x0,y0=P.min(0); x1,y1=P.max(0)
  for n in pins+heads:
    j=L.obj(m,n)
    if not pres[f-1,j]: continue
    M=L.m4(mw[f-1,j])
    if np.linalg.norm(M[:3,:3],axis=0).max()<1e-3: continue
    if n in g and g[n].get('evaluated'):
      Q,_=L.project(ci,lens,sens,corners(n,f)); a0,b0=Q.min(0); a1,b1=Q.max(0)
    else:
      Q,_=L.project(ci,lens,sens,M[:3,3][None]); a0,b0=a1,b1=Q[0]
    dx=max(a0-x1,x0-a1,0); dy=max(b0-y1,y0-b1,0)
    gap=np.hypot(dx,dy) if (dx>0 or dy>0) else -min(x1-a0,a1-x0,y1-b0,b1-y0)
    if gap<worst[0]: worst=(gap,f,n)
print('worst clearance px',worst)
