import bpy,json,sys
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender')
from bpy_extras.object_utils import world_to_camera_view as w2c
sc=bpy.context.scene
m=bpy.data.materials['Glass \u2022 object emission']
print('MAT nodes',[(n.type,n.name) for n in m.node_tree.nodes])
for n in m.node_tree.nodes:
    for i in getattr(n,'inputs',[]):
        if not i.links and hasattr(i,'default_value'): print('  ',n.name,i.name,list(i.default_value) if hasattr(i.default_value,'__len__') else i.default_value)
print('MAT diffuse',list(m.diffuse_color),'blend',m.blend_method,'anim',bool(m.node_tree.animation_data and m.node_tree.animation_data.action))
names=['Tag | speedboat \u2022 lettering','Tag | speedboat \u2022 porcelain','Tag | speedboat \u2022 leader',
'Tag | houseboat \u2022 lettering','Tag | houseboat \u2022 porcelain','Tag | houseboat \u2022 leader',
'Axis word speed','Axis word size','Axis word history']
for f in (400,440,457,500,530,539,540,700,730,800,865):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    print('FRAME',f)
    for n in names:
        o=bpy.data.objects[n]; eo=o.evaluated_get(dg)
        pts=[w2c(sc,sc.camera,eo.matrix_world@__import__('mathutils').Vector(c)) for c in eo.bound_box]
        xs=[p.x*1280 for p in pts]; ys=[(1-p.y)*720 for p in pts]
        print(n,'col',[round(v,3) for v in o.color],'scale',[round(v,4) for v in o.scale],'bbox',[round(min(xs)),round(min(ys)),round(max(xs)),round(max(ys))],'hide',o.hide_render)
for n in names:
    o=bpy.data.objects[n]
    if o.type=='FONT': print(n,'font',o.data.font.name if o.data.font else None,'size',o.data.size,'align',o.data.align_x,o.data.align_y,'extrude',o.data.extrude,'space',o.data.space_character,'offset',o.data.offset_x,o.data.offset_y,'res',o.data.resolution_u)
    else: print(n,'verts',len(o.data.vertices),'localbbox',[[round(v,4) for v in c] for c in o.bound_box][:2])
    ad=o.animation_data
    if ad and ad.action: print(n,'paths',sorted(set(fc.data_path for fc in ad.action.fcurves)))
