from pathlib import Path as P
import sys
sys.path[:0]=[str(P.cwd()),str(P.cwd()/'r2')]
import bpy,json
import numpy as np
from stage6 import cam,tab,H,O,D,A
frames=np.arange(4820,8100)
q=tab(cam,'rotation_quaternion',frames,4);p=tab(cam,'location',frames)
q=q/np.linalg.norm(q,axis=1)[:,None]
def stats(a,at):
 return [round(float(a.max()),7),int(at[a.argmax()])]
def steps(q,p,frames):
 d=np.linalg.norm(np.diff(p,axis=0),axis=1)
 angle=2*np.rad2deg(np.arccos(np.clip(abs((q[:-1]*q[1:]).sum(1)),0.,1.)))
 return {'max_degrees_and_frame':stats(angle,frames),'max_speed_fraction_of_radius_and_frame':stats(d/np.linalg.norm(p[:-1]-H,axis=1),frames),'min_radius':float(np.linalg.norm(p-H,axis=1).min())}
r={}
for name,a,b in [('arrival',4963,5156),('neighborhood',5156,7975),('exit',7975,8100)]:
 idx=(frames>=a)&(frames<=b)
 r[name]=steps(q[idx],p[idx],frames[idx])
 assert r[name]['max_degrees_and_frame'][0]<2.8
 assert r[name]['max_speed_fraction_of_radius_and_frame'][0]<.09
f=np.arange(4965,8224)
dist=[]
for i,n in enumerate(D.HOMES):
 loc=tab(O['arrow/home.'+n+'/head'],'location',f)
 dist.append(np.linalg.norm(loc-A.pos[i],axis=1).max())
r['tip_error_max']=float(max(dist))
assert max(dist)<.000002
r['same_12_tips_each_frame']=[int(f[0]),int(f[-1])]
print(r)
P('final6/qa/motion.json').write_text(json.dumps(r,indent=2))
