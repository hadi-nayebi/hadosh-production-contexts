import bpy, json, re
boats = ['GALLEON','YACHT','RUNABOUT','CANOE','KAYAK','HOUSEBOAT','SPEEDBOAT','HOVERCRAFT','LONGSHIP','TRIREME','CARRACK','CORACLE','CUTTER']
out = {'texts': [], 'caps_boat': [], 'scene': [bpy.context.scene.frame_start, bpy.context.scene.frame_end]}
for o in bpy.data.objects:
    if o.type == 'FONT':
        b = o.data.body
        f = o.data.font.name if o.data.font else None
        out['texts'].append([o.name, b, f, round(o.data.size, 4), round(o.data.shear, 3)])
        if any(re.search(r'\b%s\b' % w, b) for w in boats):
            # is it ever visible?
            out['caps_boat'].append([o.name, b, o.hide_render])
json.dump(out, open('/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v3/review/scene_text.json', 'w'), indent=0)
print('N', len(out['texts']), 'CAPS', len(out['caps_boat']))
