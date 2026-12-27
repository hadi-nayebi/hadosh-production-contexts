"""U5-12/14 follow-up (review fail): leader lines arrive WITH their tag.
Leader alpha follows the tag's own grow profile k (kit.grow_profile 8,8,3%): alpha = 0.78*k over dot..full.
Reason: in Unit 5 every connecting line enters by fading in (wire-boat lines 1995-2273), and in Cut 16 these
two leaders faded in together with their tag. Geometry (tag end follows the growing plate) is unchanged."""
import sys, bpy, json
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import motion as KIT
prof = KIT.grow_profile(8, 8, KIT.DOT)
out = {}
for name, S0 in (('Tag | speedboat • leader', 409), ('Tag | houseboat • leader', 458)):
    o = bpy.data.objects[name]
    fc = [f for f in o.animation_data.action.fcurves if f.data_path == 'color' and f.array_index == 3][0]
    full = fc.evaluate(S0 + 8)
    before = [round(fc.evaluate(f), 4) for f in range(S0 - 1, S0 + 10)]
    for i, k in enumerate(prof):
        kp = fc.keyframe_points.insert(S0 + i, full * k, options={'REPLACE', 'FAST'}); kp.interpolation = 'LINEAR'
    fc.update()
    after = [round(fc.evaluate(f), 4) for f in range(S0 - 1, S0 + 10)]
    out[name] = dict(S0=S0, full=full, before=before, after=after)
bpy.ops.wm.save_mainfile()
json.dump(out, open('/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/items/W12L/apply.json', 'w'), indent=1)
print('OK', out)
