import json, os, sys
import numpy as np
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0,os.path.join(ROOT,'kit')); sys.path.insert(0,os.path.join(ROOT,'unit2-build'))
import sparse_keys as S
from roundtrip import eval_keys, FR
L=lambda n: json.load(open(os.path.join(ROOT,'unit2-build/spec',n+'.json')))
anim,layout=L('anim'),L('layout')
names=list(layout['objects']); nidx={n:i for i,n in enumerate(names)}
loc=np.tile(np.array([layout['objects'][n]['loc'] for n in names],float),(2748,1,1))
rot=np.tile(np.array([layout['objects'][n]['rot_euler'] for n in names],float),(2748,1,1))
sca=np.tile(np.array([layout['objects'][n]['scale'] for n in names],float),(2748,1,1))
arr=dict(location=loc,rotation_euler=rot,scale=sca)
for c in anim['channels']+anim['static']:
  if c['owner_kind']=='OBJECT' and c['path'] in arr and c['owner'] in nidx:
    arr[c['path']][:,nidx[c['owner']],c['index']]=eval_keys(c['keys']) if c.get('keys') else c['value']
# compose (copy of roundtrip compose, translation only needed but do full)
def compose():
  cx,sx=np.cos(rot[...,0]),np.sin(rot[...,0]); cy,sy=np.cos(rot[...,1]),np.sin(rot[...,1]); cz,sz=np.cos(rot[...,2]),np.sin(rot[...,2])
  R=np.zeros(rot.shape[:2]+(3,3))
  R[...,0,0]=cz*cy;R[...,0,1]=cz*sy*sx-sz*cx;R[...,0,2]=cz*sy*cx+sz*sx
  R[...,1,0]=sz*cy;R[...,1,1]=sz*sy*sx+cz*cx;R[...,1,2]=sz*sy*cx-cz*sx
  R[...,2,0]=-sy;R[...,2,1]=cy*sx;R[...,2,2]=cy*cx
  W=np.zeros(rot.shape[:2]+(4,4)); W[...,:3,:3]=R*sca[:,:,None,:]; W[...,:3,3]=loc; W[...,3,3]=1
  order,seen=[],set()
  def visit(n):
    if n in seen:return
    seen.add(n);par=layout['objects'][n]['parent']
    if par in nidx:visit(par)
    order.append(n)
  for n in names:visit(n)
  world={}
  for n in order:
    o=layout['objects'][n]; mpi=np.array(o['mpi'],float)
    world[n]=(world[o['parent']]@mpi@W[:,nidx[n]]) if o['parent'] in nidx else mpi@W[:,nidx[n]]
  return world
world=compose()
cam='Camera | Wide → Tray'
def project(pts,frames):
  out=[]
  for p,f in zip(pts,frames):
    M=world[cam][f-1]; R=M[:3,:3]/np.linalg.norm(M[:3,:3],axis=0); t=M[:3,3]
    rel=(np.array(p)-t)@R; z=-rel[2]; fpx=35/36*1280
    out.append([640+fpx*rel[0]/z,360-fpx*rel[1]/z,z])
  return np.array(out)
flights=[('U2-05','ID | print canoe',41,57),('U2-10','ID | print yacht',76,92),('U2-12','ID | print galleon',110,126),
('U2-38','B013 | Card galleon',721,737),('U2-40','B013 | Card yacht',751,767),('U2-41','B013 | Card canoe',806,822),
('U2-60','Rank | canoe',1517,1533),('U2-62','Rank | yacht',1539,1555),('U2-64','Rank | galleon',1561,1577)]
# era ticket owner?
for rid,n,a,b in flights:
  if n not in world: print(rid,n,'MISSING'); continue
  fr=list(range(a,b+1)); pts=world[n][a-1:b,:3,3]; xy=project(pts,fr)
  sc=sca[a-1:b,nidx[n],0]
  # parent world at launch
  par=layout['objects'][n]['parent']
  print(f"{rid} {n} f{a}-{b} parent={par}")
  print('  world launch',np.round(pts[0],3),'land',np.round(pts[-1],3),'parent@launch',np.round(world[par][a-1,:3,3],3) if par in world else None)
  print('  screen launch',np.round(xy[0,:2],1),'land',np.round(xy[-1,:2],1),'top y',round(xy[:,1].min(),1),'at f',a+int(xy[:,1].argmin()),
        'rise_vs_launch',round(xy[0,1]-xy[:,1].min(),1),'rise_vs_land',round(xy[-1,1]-xy[:,1].min(),1),
        'xrange',round(xy[:,0].min(),1),round(xy[:,0].max(),1),'scale launch/apex/land',round(sc[0],3),round(sc[int(xy[:,1].argmin())],3),round(sc[-1],3),
        'full_scale_f',a+int(np.argmax(sc>=0.999)) if (sc>=0.999).any() else None)
  print('  local loc launch',np.round(loc[a-1,nidx[n]],3),'land',np.round(loc[b-1,nidx[n]],3))
  # bounce tail world y/z after land
  tail=world[n][b-1:b+20,:3,3]
  print('  bounce world offsets max',np.round(np.abs(tail-pts[-1]).max(axis=0),4))

print('\n--- solve g for rise>=80, up=(0,1,0.3), origin/land unchanged ---')
import motion as M
class V:
  def __init__(s,x,y,z): s.x,s.y,s.z=x,y,z
  def lerp(s,o,t): return V(s.x+(o.x-s.x)*t,s.y+(o.y-s.y)*t,s.z+(o.z-s.z)*t)
  def __add__(s,o): return V(s.x+o.x,s.y+o.y,s.z+o.z)
  def __mul__(s,k): return V(s.x*k,s.y*k,s.z*k)
  __rmul__=__mul__
for rid,n,a,b in flights:
  pts=world[n][a-1:b,:3,3]
  P0,P1=V(*pts[0]),V(*pts[-1])
  sol=M.solve_arc(P0,P1,16,V(0,1,0.3),lambda p,i,a=a: tuple(project([[p.x,p.y,p.z]],[a+i])[0,:2]),g_step=0.0005,min_above_land_px=25)
  xy=np.array(sol['pix'])
  # current implied g: fit parabola bulge: pts - lerp, / (0.5*i*(16-i)) along up approx via y
  print(rid,'g',round(sol['g'],5),'rise',round(sol['rise_px'],1),'apex_i',sol['apex_i'],'top_y',round(xy[:,1].min(),1),
        'x',round(xy[:,0].min(),1),round(xy[:,0].max(),1),'max step/2f',round(np.hypot(*(xy[2:]-xy[:-2]).T).max(),1),
        'met',sol['met'])

print('\n--- U2-64 vs Rank yacht (live spec after fix; probe world is pre-fix spec load? no: loaded at start) ---')
