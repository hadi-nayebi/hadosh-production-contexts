"""FA-J32 (dashes README, Unit 6 apply): replace the 60 per-frame 'Axis j i' rods with 6 half-axis
Geometry Nodes screen-constant dash objects through Hub|common (FAR_new), along world X/Y/Z,
span 1.5 L each way (as the rods), 20 px dash / 16 px gap, phase 8 px (gap centred on the hub),
radius/material/colour from the old rods, alpha keys = the j13 windows (0 until f318, 0.36 f340-1348,
0 by f1372). Narration reason: the axes are named while the fleet sits at the common origin (f326-1348).
Fcurve reads only (no frame_set)."""
import bpy, sys, time, json
from mathutils import Vector
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/dashes')
import gn_screen_dash as gd
t0=time.time(); OUT=sys.argv[sys.argv.index('--')+1]
sc=bpy.context.scene; hub=bpy.data.objects['Hub | common']; H=Vector(hub.location)
L=0.04044; SPAN=1.5*L
ref=bpy.data.objects['Axis 0 0']
mat=ref.active_material; rgb=tuple(ref.color[:3])
sfc=ref.animation_data.action.fcurves.find('scale',index=0) if ref.animation_data and ref.animation_data.action else None
radius=(sfc.evaluate(700) if sfc else ref.scale.x)*max(abs(v[0]) for v in ref.bound_box)
afc=ref.animation_data.action.fcurves.find('color',index=3)
akeys=[(k.co.x,k.co.y) for k in afc.keyframe_points] if afc else []
# sparse alpha: keep only where the value changes
sk=[]
for f,v in akeys:
    if not sk or abs(sk[-1][1]-v)>1e-4 or f==akeys[-1][0]: sk.append((f,v))
old=[o for o in bpy.data.objects if o.name.startswith('Axis ') and len(o.name.split())==3]
for o in old: bpy.data.objects.remove(o,do_unlink=True)
coll=bpy.data.collections.get('Dashed axes') or bpy.data.collections.new('Dashed axes')
if coll.name not in sc.collection.children: sc.collection.children.link(coll)
made=[]
for j,ax in enumerate(((1,0,0),(0,1,0),(0,0,1))):
    for sgn in (1,-1):
        end=bpy.data.objects.new('Axis end %d %s'%(j,'+' if sgn>0 else '-'),None); coll.objects.link(end)
        end.parent=hub; end.matrix_parent_inverse.identity(); end.location=Vector(ax)*sgn*SPAN; end.hide_render=True
        ob=gd.make_dash_line('Axis dash %d %s'%(j,'+' if sgn>0 else '-'),hub,end,sc.camera,20,16,8,radius=radius,
                             material=mat,color=(*rgb,0.0),collection=coll)
        for f,v in sk:
            ob.color[3]=v; ob.keyframe_insert('color',index=3,frame=f)
        for fc in ob.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation='LINEAR'
        made.append(ob.name)
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True,copy=False)
print('J32 DONE removed',len(old),'made',made,'radius',radius,'alpha_keys',sk,'secs',round(time.time()-t0,1))
