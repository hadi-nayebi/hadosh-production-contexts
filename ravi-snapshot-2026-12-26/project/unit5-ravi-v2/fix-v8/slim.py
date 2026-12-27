import bpy, resource, statistics
bpy.context.preferences.edit.use_global_undo = False
print('RSS before MB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
for im in bpy.data.images:
    try:
        im.unpack(method='USE_ORIGINAL'); print('unpacked', im.name)
    except Exception as e:
        print('unpack fail', im.name, e)
for g, wins in (('Origin grid', [(186, 879), (1744, 2224), (2972, 3236)]),
                ('Common grid', [(880, 1743), (2225, 2971)])):
    segs = [o for o in bpy.data.objects if o.name.startswith(g + ' | line') and ' | seg ' in o.name]
    peaks, n = [], 0
    for o in segs:
        ad = o.animation_data
        if not ad or not ad.action:
            continue
        fc = ad.action.fcurves.find('color', index=3)
        if not fc:
            continue
        peak = max(k.co[1] for k in fc.keyframe_points)
        peaks.append(peak)
        pts = {1: 0.0, 3236: 0.0}
        for a, b in wins:
            pts[max(1, a - 1)] = 0.0; pts[a] = peak; pts[b] = peak; pts[min(3236, b + 1)] = 0.0
        ad.action.fcurves.remove(fc)
        nf = ad.action.fcurves.new('color', index=3)
        fs = sorted(pts); nf.keyframe_points.add(len(fs))
        co = []
        for f in fs:
            co += [float(f), float(pts[f])]
        nf.keyframe_points.foreach_set('co', co)
        for kp in nf.keyframe_points:
            kp.interpolation = 'LINEAR'; kp.handle_left = kp.handle_right = kp.co
        nf.update(); n += 1
    print(g, 'alpha envelopes rewritten', n, 'median peak', round(statistics.median(peaks), 4) if peaks else None)
print('RSS after MB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
bpy.ops.wm.save_as_mainfile(filepath='/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/project/Direction-05-Ravi-v8.blend', compress=True)
print('SAVED slim v8 (J6 grid windows)')
