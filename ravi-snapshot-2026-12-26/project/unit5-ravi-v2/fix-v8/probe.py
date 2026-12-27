import bpy, json, collections
sc = bpy.context.scene
out = {'frames': [sc.frame_start, sc.frame_end], 'camera': sc.camera.name if sc.camera else None}
pre = collections.Counter(); par = collections.Counter(); anim = collections.Counter(); cons = []
objs = {}
for o in bpy.data.objects:
    p = o.name.split(' |')[0].split('.')[0]
    pre[(p, o.type)] += 1
    par[o.parent.name if o.parent else None] += 1
    ad = o.animation_data
    paths = sorted({fc.data_path for fc in ad.action.fcurves}) if ad and ad.action else []
    for path in paths: anim[path] += 1
    if ad and ad.drivers: anim['DRIVERS'] += len(ad.drivers)
    if o.data is not None and hasattr(o.data, 'shape_keys') and o.data.shape_keys: anim['SHAPEKEYS'] += 1
    for c in o.constraints: cons.append((o.name, c.type, getattr(getattr(c, 'target', None), 'name', None)))
    objs[o.name] = dict(t=o.type, parent=o.parent.name if o.parent else None, anim=paths[:6],
                        users=[c.name for c in o.users_collection], hide=o.hide_render)
out['prefix'] = sorted([[a, b, n] for (a, b), n in pre.items()], key=lambda x: -x[2])
out['parents'] = par.most_common(20)
out['anim'] = anim.most_common(40)
out['constraints'] = cons[:80]
out['handlers'] = [h.__name__ for h in bpy.app.handlers.frame_change_pre] + [h.__name__ for h in bpy.app.handlers.frame_change_post]
out['collections'] = [(c.name, len(c.objects)) for c in bpy.data.collections]
json.dump(out, open('/tmp/u5/probe.json', 'w'), indent=1)
json.dump(objs, open('/tmp/u5/objs.json', 'w'), indent=0)
