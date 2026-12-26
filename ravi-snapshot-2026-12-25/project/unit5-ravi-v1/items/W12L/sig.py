import bpy, json, sys, hashlib
out = sys.argv[sys.argv.index('--') + 1]
d = {}
for o in bpy.data.objects:
    ad = o.animation_data
    if not ad or not ad.action: continue
    for fc in ad.action.fcurves:
        h = hashlib.md5(repr([(round(k.co[0], 3), round(k.co[1], 7)) for k in fc.keyframe_points]).encode()).hexdigest()
        d['%s|%s|%d' % (o.name, fc.data_path, fc.array_index)] = h
json.dump(d, open(out, 'w'))
