"""Probe built whole blend: centre raycast occluder, amber ball bounds/material,
override route for linked CRT shell. In-memory only, never saves."""
import bpy
from mathutils import Vector
sc=bpy.context.scene
print('scene',sc.name,'frames',sc.frame_start,sc.frame_end,'camera',sc.camera.name if sc.camera else None)
amber=bpy.data.objects.get('Amber \u2022 CRT phosphor')
print('amber',amber,'parent',amber.parent.name if amber.parent else None,'lib',amber.library,
      'mesh',amber.data.name,'verts',len(amber.data.vertices))
bb=[Vector(c) for c in amber.bound_box]
print('amber bound_box min', [round(min(v[i] for v in bb),4) for i in range(3)],
      'max',[round(max(v[i] for v in bb),4) for i in range(3)])
mat=amber.data.materials[0]
print('amber material',mat.name,'lib',mat.library,'blend',mat.blend_method if hasattr(mat,'blend_method') else '?')
if mat.use_nodes:
 for n in mat.node_tree.nodes:
  print(' node',n.type,n.name, [(i.name, getattr(i,'default_value',None)) for i in n.inputs if hasattr(i,'default_value') and not i.is_linked][:6])
for name in ('CRT | glass','CRT | cream housing','B048 | Interior'):
 o=bpy.data.objects.get(name)
 print(name,'lib',o.library.filepath if o.library else None,'override',bool(o.override_library),
       'hide_render',o.hide_render,'anim',bool(o.animation_data and o.animation_data.action),
       'collections',[c.name for c in o.users_collection])
dg=bpy.context.evaluated_depsgraph_get()
for f in (1949,1950,1962):
 sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
 cam=sc.camera.evaluated_get(dg)
 origin=cam.matrix_world.translation.copy()
 direction=(cam.matrix_world.to_3x3() @ Vector((0,0,-1))).normalized()
 hit,loc,norm,idx,obj,matrix=sc.ray_cast(dg,origin,direction,distance=10.0)
 print(f'RAY f{f} cam', [round(v,4) for v in origin],'hit',hit,
       'object',obj.name if obj else None,'dist',round((loc-origin).length,4) if hit else None,
       'amber_hide',amber.evaluated_get(dg).hide_render,'amber_scale',[round(v,5) for v in amber.evaluated_get(dg).scale])
# override test: linked CRT glass
glass=bpy.data.objects['CRT | glass']
print('glass override_hierarchy_create available',hasattr(glass,'override_hierarchy_create'))
try:
 ov=glass.override_hierarchy_create(sc,bpy.context.view_layer)
 print('override result',ov, ov.name if ov else None,'lib',ov.library if ov else None,
       'collections',[c.name for c in ov.users_collection] if ov else None)
 print('objects named CRT | glass',[(o.name,bool(o.library),bool(o.override_library),o.hide_render) for o in bpy.data.objects if o.name.startswith('CRT | glass')])
except Exception as e:
 print('override failed',type(e).__name__,e)
print('PROBE DONE (no save)')
