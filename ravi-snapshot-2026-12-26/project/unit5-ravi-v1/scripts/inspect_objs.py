import bpy, json, sys
pref = ['Tag', 'Keystone', 'Name', 'Distant', 'Head |', 'Print accent', 'Print example', 'Ending', 'Root', 'Suffix']
out = {}
for o in bpy.data.objects:
    if not any(o.name.startswith(p) for p in pref):
        continue
    d = dict(parent=o.parent.name if o.parent else None, loc=list(o.location), scale=list(o.scale),
             flat=o.get('flat'), bloom=o.get('bloom'), color=list(o.color), type=o.type, keys={})
    ad = o.animation_data
    if ad and ad.action:
        d['action'] = ad.action.name
        d['users'] = ad.action.users
        for fc in ad.action.fcurves:
            d['keys']['%s[%d]' % (fc.data_path, fc.array_index)] = [(round(k.co[0], 2), round(k.co[1], 5), k.interpolation) for k in fc.keyframe_points]
    out[o.name] = d
json.dump(out, open(sys.argv[-1], 'w'), indent=0)
print('n', len(out))
