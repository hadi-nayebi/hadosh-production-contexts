"""Test: override the 8 linked CRT shell objects, hide them, render ending.
In-memory on built whole blend; renders to work dir only, never saves blend."""
import bpy, os
sc=bpy.context.scene
TAIL=['CRT | tapered rear hood','CRT | shell gasket','CRT | cream housing','CRT | shadow recess',
 'CRT | bevel lip','CRT | screen surround','CRT | face gasket','CRT | glass']
for name in TAIL:
 src=[o for o in bpy.data.objects if o.name==name and o.library]
 print(name,'linked copies',len(src))
 ov=src[0].override_hierarchy_create(sc,bpy.context.view_layer)
 print(' override',ov.name,'lib',ov.library,'colls',[c.name for c in ov.users_collection],
       'parent',ov.parent.name if ov.parent else None)
 ov.hide_render=True
 # key like L4b would: visible 1-1949 hidden 1950-1962
 ov.hide_render=False; ov.keyframe_insert('hide_render',frame=1)
 ov.hide_render=True; ov.keyframe_insert('hide_render',frame=1950)
 if ov.animation_data and ov.animation_data.action:
  for fc in ov.animation_data.action.fcurves:
   for kp in fc.keyframe_points: kp.interpolation='CONSTANT'
print('glass-named',[(o.name,bool(o.library),bool(o.override_library)) for o in bpy.data.objects if o.name=='CRT | glass'])
# amber parent now?
amber=bpy.data.objects['Amber \u2022 CRT phosphor']
print('amber parent',amber.parent.name,'parent lib',bool(amber.parent.library),'parent override',bool(amber.parent.override_library))
sc.render.resolution_percentage=25
sc.cycles.samples=4
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'probe-override-f####')
sc.render.filepath=out
for f in (1949,1950,1962):
 sc.frame_set(f)
 dg=bpy.context.evaluated_depsgraph_get()
 print(f'frame {f} evaluated hide:',[(n,[o.evaluated_get(dg).hide_render for o in bpy.data.objects if o.name==n]) for n in ('CRT | glass','CRT | shell gasket')])
 bpy.ops.render.render(write_still=False)
 img=bpy.data.images['Render Result']
 w,h=img.size; px=list(img.pixels)
 i=((h//2)*w+(w//2))*4
 print(f'RENDER f{f} size {w}x{h} centre RGBA',[round(v,3) for v in px[i:i+4]])
 img.save_render(os.path.join(os.path.dirname(os.path.abspath(__file__)),f'probe-override-f{f}.png'),scene=sc)
print('PROBE OVERRIDE DONE')
