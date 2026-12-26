import bpy, sys, json, collections
import numpy as np
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/atomic')
import bpy_tracks as T
sc=bpy.context.scene; fr=T.frames()
# inventory axis/datum/pill/word objects
inv=[o.name for o in sc.objects if o.name.startswith(('Axis','Datum'))]
print('AXIS/DATUM count',len(inv))
print(sorted(inv))
# drift scan f858->975 via fcurve loc evaluate (unparented only; report parented separately)
drift=np.array([0.00302,-0.00363,0.00294])
hits=[]; movers=[]
for o in sc.objects:
    if o.name.startswith(('Origin grid','Common grid')): continue
    if o.parent is not None: continue
    a=T.read(o,'location',np.array([858,920,975]))
    d=a[2]-a[0]
    if np.linalg.norm(d-drift)<0.0008: hits.append(o.name)
    elif np.linalg.norm(d)>0.002: movers.append((o.name,np.round(d,4).tolist()))
print('DRIFT-MATCH count',len(hits)); print(sorted(hits))
print('OTHER MOVERS f858-975 count',len(movers)); 
for m in movers[:40]: print(m)
# pill/word history + datum tracks summary
for n in ('Axis pill history','Axis word history'):
    o=bpy.data.objects[n]; tr=T.read_all(o,fr); vis=T.visible(tr)
    print(n,o.type,'vis',[(int(fr[a]),int(fr[b])) for a,b in T.spans(vis)],
          'dims',np.round(np.array(o.bound_box[:]).max(0)-np.array(o.bound_box[:]).min(0),3).tolist())
    for f in (400,500,600,700,800):
        i=f-1
        if vis[i]: print(f"  f{f} loc={np.round(tr['location'][i],4).tolist()} scale={np.round(tr['scale'][i],5).tolist()} alpha={tr['color'][i,3]:.3f}")
# grille scale behaviour: tick scale x at frames; rotation constant?
o=bpy.data.objects['Axis size + 5']; tr=T.read_all(o,fr)
for f in (710,748,800,858,880,920,967,975):
    i=f-1; print('tick+5 f',f,'scale',np.round(tr['scale'][i],6).tolist(),'quat',np.round(tr['rotation_quaternion'][i],5).tolist())
# all axis tick names by axis
for k in ('size','speed','history'):
    names=sorted([n for n in inv if n.startswith(f'Axis {k} ')], key=lambda s:(len(s),s))
    print(k,len(names),names)
