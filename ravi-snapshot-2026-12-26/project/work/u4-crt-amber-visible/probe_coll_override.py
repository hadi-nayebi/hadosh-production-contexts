"""Test whole static-set collection override + hide 8 shell parts + render ending."""
import bpy, os
sc=bpy.context.scene
TAIL=['CRT | tapered rear hood','CRT | shell gasket','CRT | cream housing','CRT | shadow recess',
 'CRT | bevel lip','CRT | screen surround','CRT | face gasket','CRT | glass']
colls=[c for c in bpy.data.collections if c.name=='Workshop set']
print('Workshop set colls',[(c.name,bool(c.library),len(c.all_objects)) for c in colls],
      'scene children',[c.name for c in sc.collection.children])
linked=[c for c in colls if c.library][0]
ov=linked.override_hierarchy_create(sc,bpy.context.view_layer,do_fully_editable=True)
print('override coll',ov.name if ov else None,'lib',ov.library if ov else None,
      'objects',len(ov.all_objects) if ov else None)
print('scene children after',[c.name for c in sc.collection.children])
# unlink linked, link override if needed
if linked.name in [c.name for c in sc.collection.children]:
 sc.collection.children.unlink(linked); print('unlinked linked coll')
if ov.name not in [c.name for c in sc.collection.children]:
 sc.collection.children.link(ov); print('linked override coll')
for name in TAIL:
 cands=[o for o in bpy.data.objects if o.name==name]
 print(name,[(bool(o.library),bool(o.override_library)) for o in cands])
 ed=[o for o in cands if o.library is None]
 assert len(ed)==1,(name,len(ed))
 o=ed[0]; o.hide_render=False; o.keyframe_insert('hide_render',frame=1)
 o.hide_render=True; o.keyframe_insert('hide_render',frame=1950)
 for fc in o.animation_data.action.fcurves:
  for kp in fc.keyframe_points: kp.interpolation='CONSTANT'
amber=bpy.data.objects['Amber \u2022 CRT phosphor']
print('amber parent lib/override',bool(amber.parent.library),bool(amber.parent.override_library))
sign=[o for o in bpy.data.objects if 'LANGUAGE' in o.name]
print('sign objects',[(o.name,bool(o.library),o.hide_render) for o in sign])
sc.render.resolution_percentage=25; sc.cycles.samples=4
for f in (1949,1950,1962):
 sc.frame_set(f); bpy.ops.render.render(write_still=False)
 img=bpy.data.images['Render Result']; w,h=img.size; px=list(img.pixels)
 i=((h//2)*w+(w//2))*4
 print(f'RENDER f{f} centre RGBA',[round(v,3) for v in px[i:i+4]])
 img.save_render(os.path.join(os.path.dirname(os.path.abspath(__file__)),f'probe-coll-f{f}.png'),scene=sc)
print('PROBE COLL DONE')
