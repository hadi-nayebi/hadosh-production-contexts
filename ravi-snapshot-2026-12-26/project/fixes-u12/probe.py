import bpy, os, json
out = {'file': bpy.data.filepath, 'frames': [bpy.context.scene.frame_start, bpy.context.scene.frame_end], 'fonts': [(f.name, f.filepath, f.packed_file is not None) for f in bpy.data.fonts], 'obj': []}
for ob in bpy.data.objects:
    if ob.type == 'FONT' and any(k in ob.name for k in ('Words', 'First numbers', 'English', 'Numbers')):
        d = ob.data
        out['obj'].append(dict(n=ob.name, body=d.body, font=d.font.name, fp=os.path.basename(d.font.filepath), off=round(d.offset, 5), bev=round(d.bevel_depth, 5), bres=d.bevel_resolution, ext=round(d.extrude, 5), size=d.size, loc=[round(v, 5) for v in ob.location], parent=ob.parent.name if ob.parent else None, mat=[m.name for m in d.materials if m], anim=bool(ob.animation_data and ob.animation_data.action), dataanim=bool(d.animation_data and d.animation_data.action)))
for ob in bpy.data.objects:
    if 'Right means larger' in ob.name or 'B016' in ob.name:
        ad = ob.animation_data
        keys = {}
        if ad and ad.action:
            for fc in ad.action.fcurves:
                keys['%s[%d]' % (fc.data_path, fc.array_index)] = [(round(k.co[0], 2), round(k.co[1], 5)) for k in fc.keyframe_points]
        out['obj'].append(dict(n=ob.name, type=ob.type, parent=ob.parent.name if ob.parent else None, keys=keys, hide_render=ob.hide_render))
print('PROBE' + json.dumps(out))
