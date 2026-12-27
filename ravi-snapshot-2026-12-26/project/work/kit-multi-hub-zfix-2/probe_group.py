"""KIT-MULTI-HUB-ZFIX-2 probe: which SZ Screen Dash group actually runs, and dash
clusters parented vs identity for (a) the live linked group from kit/assets/grid.blend
and (b) a fresh build_group() group from the current gn_screen_dash.py code (what a
rebuilt library would store). Parent-only route: both must be identical, and the
fresh group must carry 0 Self Object nodes (no world-position math)."""
import os, sys
import bpy
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
sys.path.insert(0, os.path.join(ROOT, 'origin-grid', 'stability', 'dashes'))
import arrow_layer as AL
import gn_screen_dash as gd

O=(0.,0.,0.); d4=(-0.57735,-0.57735,0.57735)
FAR=tuple(O[i]-1.023*d4[i] for i in range(3))
sets={'hubs':{'Hub | local':list(O),'Hub | distant':list(FAR)},'z_story_frame':393,'grids':[
 dict(name='U5 local 1',hub='Hub | local',size=1.0,appear=217,leave=929,pulses=[],env='computer',z_axis=False,z_axis_reason='x',reason='proof'),
 dict(name='U5 distant 1',hub='Hub | distant',size=1.0,appear=930,leave=1814,pulses=[],env='computer',z_axis=True,z_axis_reason='x',reason='proof')]}
hubs=AL.plan_hubs(sets); plan=dict(hubs=hubs,grids=AL.plan_grids(sets,hubs),arrows=[],leaders=[])
sc=bpy.context.scene; sc.frame_start,sc.frame_end=1,1900
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'))
sc.collection.objects.link(cam); cam.location=(3,-3,2); sc.camera=cam
coll=bpy.data.collections.new('U5 | arrows'); sc.collection.children.link(coll)
hub_objs=AL.build_hubs(bpy,plan,coll); made=AL.build_grids(bpy,plan,hub_objs,cam)
rulers=[o for o in made['U5 distant 1']['z'] if o.type=='MESH']
assert len(rulers)==2, [o.name for o in rulers]

def clusters(o):
    sc.frame_set(1400); dg=bpy.context.evaluated_depsgraph_get()
    ev=o.evaluated_get(dg); me=ev.to_mesh()
    zs=sorted(round((ev.matrix_world@v.co).z,6) for v in me.vertices)
    ev.to_mesh_clear()
    if not zs: return (0,[])
    cl=[]; s=p=zs[0]
    for z in zs[1:]:
        if z-p>0.01: cl.append((s,p)); s=z
        p=z
    cl.append((s,p)); return (len(zs),cl)

def census(o):
    ng=o.modifiers['Screen dash'].node_group
    return (ng.name, ng.library.filepath if ng.library else None,
            sum(1 for n in ng.nodes if n.bl_idname=='GeometryNodeSelfObject'))

def report(tag):
    out={}
    for o in rulers:
        out[o.name]=clusters(o)
        print(tag,o.name,'parent',o.parent.name if o.parent else None,
              'group/library/selfobject_nodes',census(o),'dash',out[o.name])
    return out

fails=[]
def check(tag, parented, identity):
    # identical = same vertex count, same cluster count, endpoints within 2e-6
    # (float32 matrix rounding; a changed dash pattern moves endpoints by ~1e-2)
    for name in parented:
        (na,ca),(nb,cb)=parented[name],identity[name]
        maxdiff=max((abs(x-y) for pa,pb in zip(ca,cb) for x,y in zip(pa,pb)),default=0.0)
        ok = na==nb>0 and len(ca)==len(cb) and maxdiff<=2e-6
        print('CHECK',tag,name,'identical' if ok else 'DIFFER',na,nb,'clusters',len(ca),len(cb),'max_endpoint_diff',maxdiff)
        if not ok: fails.append((tag,name))

saved=[(o.parent,tuple(o.location)) for o in rulers]
live_p=report('LIVE-PARENTED')
for o in rulers:
    o.parent=None; o.matrix_parent_inverse.identity(); o.location=(0,0,0)
live_i=report('LIVE-IDENTITY')
check('live-linked',live_p,live_i)
for o,(par,loc) in zip(rulers,saved):
    o.parent=par; o.matrix_parent_inverse.identity(); o.location=loc
# Simulate rebuilt library: fresh group from current gn_screen_dash.build_group()
old=bpy.data.node_groups.get(gd.GROUP)
print('OLDGROUP',old.name if old else None,'library',old.library.filepath if old and old.library else None,
      'users',old.users if old else None)
gd.GROUP='SZ Screen Dash | zfix2-fresh'
fresh=gd.build_group()
fresh_self=sum(1 for n in fresh.nodes if n.bl_idname=='GeometryNodeSelfObject')
print('FRESHGROUP',fresh.name,'library',fresh.library,'selfobject_nodes',fresh_self)
if fresh_self!=0: fails.append(('fresh-selfobject',fresh_self))
for o in rulers: o.modifiers['Screen dash'].node_group=fresh
fresh_p=report('FRESH-PARENTED')
for o in rulers:
    o.parent=None; o.matrix_parent_inverse.identity(); o.location=(0,0,0)
fresh_i=report('FRESH-IDENTITY')
check('fresh-code',fresh_p,fresh_i)
check('live-vs-fresh-parented',live_p,fresh_p)
print('PROBE', 'FAIL '+repr(fails) if fails else 'PASS')
sys.exit(1 if fails else 0)
