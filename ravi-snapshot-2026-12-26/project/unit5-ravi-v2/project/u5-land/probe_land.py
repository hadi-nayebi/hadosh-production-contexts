import bpy
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene; cam=s.camera
print('SCENE',s.frame_start,s.frame_end,'objects',len(bpy.data.objects),'cam',cam.name,'res',s.render.resolution_x,s.render.resolution_y)
for o in bpy.data.objects:
    if 'mean' in o.name.lower():
        ad=o.animation_data
        chans=[]
        if ad and ad.action:
            for fc in ad.action.fcurves:
                ks=[k.co.x for k in fc.keyframe_points]
                if ks: chans.append((fc.data_path,fc.array_index,len(ks),min(ks),max(ks)))
        print('MEANOBJ',repr(o.name),o.type,'parent',o.parent.name if o.parent else None,'hide_render',o.hide_render)
        for c in chans: print('   ',c)
        if o.type=='MESH': print('    dims',[round(d,5) for d in o.dimensions],'verts',len(o.data.vertices))
def px(o,f):
    s.frame_set(f); bpy.context.view_layer.update()
    pts=[world_to_camera_view(s,cam,o.matrix_world @ __import__('mathutils').Vector(c)) for c in o.bound_box]
    xs=[p.x*1280 for p in pts]; ys=[p.y*720 for p in pts]; zs=[p.z for p in pts]
    return (max(xs)-min(xs),max(ys)-min(ys),min(zs),o.matrix_world.translation.copy(),tuple(o.scale))
heads=[o for o in bpy.data.objects if 'mean' in o.name.lower() and o.type=='MESH']
for o in heads:
    print('PX',repr(o.name))
    for f in (1500,1700,1785,1900,2100,2300,2600,2850,2972,3050,3075,3150,3200,3236):
        w,h,z,loc,sc=px(o,f)
        print(f'  f{f} w={w:.1f} h={h:.1f} depth={z:.4f} loc={[round(v,4) for v in loc]} scale={[round(v,6) for v in sc]}')
# blank cards: card-like names, alpha/scale at f475
s.frame_set(475); bpy.context.view_layer.update()
for o in bpy.data.objects:
    n=o.name.lower()
    if any(k in n for k in ('card','readout','blank','plaque')):
        print('CARD',repr(o.name),o.type,'scale',[round(v,6) for v in o.scale],'loc',[round(v,3) for v in o.matrix_world.translation])
