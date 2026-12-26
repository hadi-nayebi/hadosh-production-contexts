import bpy, json
rows = []
users = {}
for o in bpy.data.objects:
    ad = o.animation_data
    if ad and ad.action: users.setdefault(ad.action.name, []).append(o.name)
for ac in bpy.data.actions:
    on = users.get(ac.name, ['?'])[0]
    for fc in ac.fcurves:
        v = [fc.evaluate(f) for f in (1960, 1961, 1962, 1963, 1964)]
        mx = max(abs(x) for x in v) or 1
        # 1962 not between its neighbours' trend and not equal to either side
        if min(abs(v[2] - v[1]), abs(v[2] - v[3])) > 0.05 * mx:
            rows.append([on, fc.data_path, fc.array_index, [round(x, 5) for x in v]])
import collections
c = collections.Counter((r[0].split(' ')[0] + ' ' + r[0].split(' ')[1] if ' ' in r[0] else r[0], r[1]) for r in rows)
print('ODD', len(rows), dict(c)); print(json.dumps(rows[:15]))
# objects without action but with node-tree anim?
na = [m.name for m in bpy.data.materials if m.node_tree and m.node_tree.animation_data and m.node_tree.animation_data.action]
print('NODE ANIM MATS', len(na))
