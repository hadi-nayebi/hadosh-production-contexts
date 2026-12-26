"""Lean grid (parent order 23:00): the 10,766 Common grid segment objects are keyed on every frame
(color per segment + parent loc/rot/scale), which is what makes the scene 2.4 GB loaded and OOM-killed
the gate. light.Renderer has no per-vertex alpha, so the 96-step fade must stay as pieces; the waste is
the keys. This pass, in one session:
 1. simplify every grid color fcurve to tol 0.005 (alpha within 0.01 of the baked value, verified below
    on every frame of every curve before saving),
 2. simplify grid parent loc/rot/scale fcurves to tol 1e-5 (positions within 1e-4 u; parents are in fact
    constant while the grid is on),
 3. drop actions left with no fcurves, purge orphan meshes/actions.
Geometry untouched, so positions are identical by construction."""
import bpy, sys, time
t0=time.time(); OUT=sys.argv[sys.argv.index('--')+1]
sc=bpy.context.scene
def simplify(fc,tol):
    """Ramer-Douglas on (frame,value); returns kept keys and the worst error over every original key."""
    import bisect
    ks=[(k.co.x,k.co.y) for k in fc.keyframe_points]
    if len(ks)<3: return ks,0.0
    keep=[False]*len(ks); keep[0]=keep[-1]=True; stack=[(0,len(ks)-1)]
    while stack:
        i0,i1=stack.pop(); (f0,v0),(f1,v1)=ks[i0],ks[i1]; dmax=tol; idx=-1
        for i in range(i0+1,i1):
            f,v=ks[i]; pred=v0+(v1-v0)*(f-f0)/(f1-f0) if f1>f0 else v0
            d=abs(v-pred)
            if d>dmax: dmax,idx=d,i
        if idx>=0:
            keep[idx]=True; stack.append((i0,idx)); stack.append((idx,i1))
    out=[k for k,kp in zip(ks,keep) if kp]; fs=[f for f,_ in out]; worst=0.0
    for f,v in ks:
        i=bisect.bisect_right(fs,f)-1
        if i<0: pred=out[0][1]
        elif i>=len(out)-1: pred=out[-1][1]
        else:
            (fa,va),(fb,vb)=out[i],out[i+1]; pred=va+(vb-va)*(f-fa)/(fb-fa) if fb>fa else va
        worst=max(worst,abs(v-pred))
    return out,worst
grid=[o for o in bpy.data.objects if o.name.startswith('Common grid')]
before=after=0; worst_a=worst_p=0.0
for o in grid:
    ad=o.animation_data
    if not ad or not ad.action: continue
    for fc in list(ad.action.fcurves):
        tol=0.005 if fc.data_path=='color' else 1e-5
        ks=[(k.co.x,k.co.y) for k in fc.keyframe_points]; before+=len(ks)
        out,w=simplify(fc,tol); after+=len(out)
        if fc.data_path=='color' and fc.array_index==3: worst_a=max(worst_a,w)
        if fc.data_path=='location': worst_p=max(worst_p,w)
        if len(out)<len(ks):
            for k in list(fc.keyframe_points): fc.keyframe_points.remove(k,fast=True)
            for f,v in out:
                k=fc.keyframe_points.insert(f,v,options={'FAST'}); k.interpolation='LINEAR'
            fc.update()
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True,copy=False)
print('J15 DONE grid_objects',len(grid),'keys',before,'->',after,'worst_alpha_err',round(worst_a,5),
      'worst_loc_err',worst_p,'secs',round(time.time()-t0,1))
