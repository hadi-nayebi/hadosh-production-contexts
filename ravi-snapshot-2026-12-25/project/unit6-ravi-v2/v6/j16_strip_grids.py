"""Hadi 23:22: no rebuilt grids, no unresearched dash objects. Dump the baked Common grid + Axis rod
positions/alpha to JSON (for verifying the researched library asset later), remove those objects,
keep Hub|common and Hub|local, save v6 lean. Fcurve reads only, no frame_set."""
import bpy, sys, time, json
t0=time.time(); OUT,JSONP=sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+3]
sc=bpy.context.scene
def fc(o,p,i):
    if o.animation_data and o.animation_data.action:
        c=o.animation_data.action.fcurves.find(p,index=i)
        if c: return c
    return None
def sparse(c):
    if not c: return []
    out=[]
    for k in c.keyframe_points:
        if not out or abs(out[-1][1]-k.co.y)>1e-4: out.append([round(k.co.x,1),round(k.co.y,5)])
    return out
dump=dict(hubs={h:[round(x,6) for x in bpy.data.objects['Hub | '+h].location] for h in ('common','local')},
          grid_windows=[dict(hub='common',a=1,b=1348,pulse=558,why='fleet arrows from common origin subject; axes named'),
                        dict(hub='common',a=1630,b=2346,why='take a copy back to the common origin; house fan')],
          dash_windows=[dict(hub='common',a=326,b=1348,axes='world X/Y/Z half-axes span 1.5L',alpha=0.36)],
          objects={})
grid=[o for o in bpy.data.objects if o.name.startswith('Common grid') or o.name.startswith('Origin grid')]
axes=[o for o in bpy.data.objects if o.name.startswith('Axis ') and len(o.name.split())==3]
for o in grid:
    if o.parent is None:  # line parents carry origin/axes/scale
        dump['objects'][o.name]=dict(loc=[round(x,6) for x in o.location],
            scale_sparse={i:sparse(fc(o,'scale',i))[:8] for i in range(3)})
for o in axes:
    dump['objects'][o.name]=dict(loc=[round(x,6) for x in o.location],color=[round(x,4) for x in o.color],
        alpha_sparse=sparse(fc(o,'color',3)),scale=[round(x,6) for x in o.scale])
dump['counts']=dict(grid_objects=len(grid),axis_rods=len(axes))
json.dump(dump,open(JSONP,'w'),indent=1)
for o in grid+axes: bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True,copy=False)
print('J16 DONE',json.dumps(dump['counts']),'objects_left',len(bpy.data.objects),'secs',round(time.time()-t0,1))
