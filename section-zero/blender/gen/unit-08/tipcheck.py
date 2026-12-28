"""Inspect the saved Cycles geometry at the surface. Run in Blender after build."""
from pathlib import Path
import sys,json,hashlib
import bpy
import numpy as np

def require(ok,msg):
    if not ok:raise ValueError(msg)

def vertices(block):
    a=np.empty(len(block.data)*3,dtype=np.float32)
    block.data.foreach_get('co',a)
    return a.reshape(-1,6,3).astype(np.float64)

def survey():
    sc=bpy.context.scene
    field=sc.objects['ATLAS • Surface dots']
    root=sc.objects['ATLAS • Concept sphere']
    keys=field.data.shape_keys.key_blocks
    require('Flight • printed tips' in keys,'Surface points disappear when contour ink arrives')
    base=vertices(keys['Points'])
    folded=vertices(keys['Only the map'])
    paper=keys['Flight • printed tips']
    require(paper.relative_key.name=='Only the map' and field.parent==root,'Unexpected reference mesh or sphere parent')
    require(len(base)==root.get('point_count',11520) and len(base)==len(folded),'Missing original points')
    center=base.mean(axis=1)
    pts=vertices(paper)
    rad=np.linalg.norm(pts-pts.mean(axis=1,keepdims=True),axis=2).max(axis=1)
    included=rad>.0001
    directions=pts.mean(axis=1)
    projected=directions/np.linalg.norm(directions,axis=1)[:,None]
    drift=float(np.max(np.linalg.norm(projected-center,axis=1)))
    require(drift<2e-6 and np.max(np.abs(folded-center[:,None,:]))<2e-6,'A point slid along the surface')
    count=int(included.sum())
    require(count==field['printed_bearings'] and .99*len(base)<count<len(base),'Wrong number of printed bearings')
    require(np.max(rad)<.0012 and np.min(rad[included])>.0005,'Check the size of a printed mark')
    require(int((~included).sum())==field['type_clearances'],'Check letter clearances')
    prop='Printed tips'
    fcs=root.animation_data.action.fcurves
    def curve(key):
        return next(c for c in fcs if c.data_path=='["'+key+'"]')
    carried=curve(prop)
    energy=curve('Point field')
    off=next(c for c in field.animation_data.action.fcurves if c.data_path=='hide_render')
    entry,settled,lift,exit=[int(carried.keyframe_points[k].co.x) for k in (0,2,3,4)]
    require(entry<settled<1433<2210<lift<exit,'Close view is not fully covered')
    samples=[]
    for f in range(sc.frame_start,sc.frame_end+1):
        w=carried.evaluate(f)
        if entry<=f<=exit:
            require(off.evaluate(f)<.5 and energy.evaluate(f)>.07,'Point field goes dark at frame '+str(f))
            if settled<=f<=lift:
                require(w>.999 and .10<=energy.evaluate(f)<=.21,'Map points overtake or disappear beneath type')
        else:
            require(abs(w)<1e-7,'Point detail outside the flight')
    for f in [entry,settled,1450,1595,1920,2110,2210,lift,exit]:
        sc.frame_set(f)
        ev=field.evaluated_get(bpy.context.evaluated_depsgraph_get())
        a=np.empty(len(ev.data.vertices)*3,dtype=np.float32)
        ev.data.vertices.foreach_get('co',a)
        arr=a.reshape(-1,6,3)
        if settled<=f<=lift:
            require(np.max(abs(arr-pts))<1e-6 and not ev.hide_render,'Surface points missing from evaluated mesh')
        samples.append([f,round(float(root[prop]),5),round(float(root['Point field']),5)])
    return dict(ok=True,scene_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
                registered=len(base),printed=count,type_clearances=len(base)-count,
                peak_direction_error=drift,window=[entry,settled,lift,exit],
                evaluated_frame_weight_gain=samples)

if __name__=='__main__':
    out=Path(sys.argv[sys.argv.index('--')+1])
    result=survey()
    out.write_text(json.dumps(result,indent=2)+'\n')
    print('Verified',result['printed'],'printed tips through both transitions')
