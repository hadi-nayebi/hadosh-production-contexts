import bpy, json
names = ['B022 | Label galleon','B022 | Label yacht','B022 | Label runabout','Caption | canoe','Caption | kayak',
 'Word | coracle','Word | longship','Word | trireme','Word | carrack','Word | hovercraft','Word | houseboat','Word | speedboat',
 'Word | galleon','Word | canoe','B022 | Boat galleon.002','English dictionary','Dictionary']
sc=bpy.context.scene
print('CAMERA', sc.camera.name, 'frame_end', sc.frame_end)
for n in names:
    o=bpy.data.objects.get(n)
    if not o: print('MISSING', n); continue
    ad=o.animation_data
    fc=[(c.data_path,c.array_index,[(round(k.co.x),round(k.co.y,4),k.interpolation) for k in c.keyframe_points][:14]) for c in ad.action.fcurves] if ad and ad.action else []
    print('OBJ', n, 'type', o.type, 'parent', o.parent.name if o.parent else None, 'children', [c.name for c in o.children][:8], 'props', {k:(list(v) if hasattr(v,'__len__') and not isinstance(v,str) else v) for k,v in o.items() if k!='_RNA_UI'} )
    for f in fc: print('   ', f)
for o in bpy.data.objects:
    if 'dict' in o.name.lower() or 'book' in o.name.lower(): print('BOOKISH', o.name, tuple(round(x,3) for x in o.matrix_world.translation), o.dimensions[:])
