"""U6-37 leader follow-up: the 'house' leader's VISIBLE strength follows the tag's grow k.
Measured (steps_before.json): rendered line brightness ~ bg + c*sqrt(alpha), so alpha = full*k made the line jump
37->80 levels in one frame (largest step 43, vs 14-21 for Cut 16 and the ID leaders). alpha = full*k^2 makes the
visible strength track k. Keys: dot frame..full (8 grow frames) only; geometry/bounce untouched.
usage: blender -b <blend> -P apply.py -- <offset>   (0 = merged scene, 6 = RETIMED)"""
import sys, json, bpy
off = int(sys.argv[sys.argv.index('--') + 1])
k = json.load(open('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W37/apply.json'))[0]['grow']
S0 = 1913 + off
o = bpy.data.objects['Long label']
fc = [f for f in o.animation_data.action.fcurves if f.data_path == 'color' and f.array_index == 3][0]
full = fc.evaluate(S0 + 8); before = [round(fc.evaluate(f), 4) for f in range(S0 - 1, S0 + 10)]
for i, kk in enumerate(k):
    kp = fc.keyframe_points.insert(S0 + i, full * kk * kk, options={'REPLACE', 'FAST'}); kp.interpolation = 'LINEAR'
fc.update()
after = [round(fc.evaluate(f), 4) for f in range(S0 - 1, S0 + 10)]
bpy.ops.wm.save_mainfile()
json.dump(dict(S0=S0, full=full, before=before, after=after), open('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W37L/apply_%d.json' % off, 'w'))
print('APPLY OK', S0, before, after)
