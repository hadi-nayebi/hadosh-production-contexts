"""One Blender session for B6 -> B9 -> B10 on Unit 6 v5 (slot job, inside the render-slot flock, -t 2):
  B_SAVE=<out.blend> blender -b Direction-06-Ravi-v5.blend -t 2 --python run_b6_b9_b10.py
Each edit is timed and asserted on its own; the scene is saved only if all three pass. Refuses to overwrite
the input and refuses any v4b file. B9 before B10 (label ends of the lines read the labels' world positions)."""
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
out = os.environ.get('B_SAVE'); assert out, 'set B_SAVE'
src = os.path.abspath(bpy.data.filepath)
assert os.path.abspath(out) != src, 'refusing to overwrite the input blend'
assert 'v4b' not in os.path.basename(src) and 'v4b' not in os.path.basename(out), 'never touch v4b'
import b6_u6_heads_world_dir as b6, b9_u6_labels_world_anchor as b9, b10_u6_lines_world_rods as b10
res = {}
for name, mod in (('B6', b6), ('B9', b9), ('B10', b10)):
    t = time.time(); mod.run(); res[name] = round(time.time() - t, 2)
    print(f'{name} PASS in {res[name]} s', flush=True)
t = time.time(); bpy.ops.wm.save_as_mainfile(filepath=out); res['save_s'] = round(time.time() - t, 2)
print('B6-B10 SAVED', out, json.dumps(res))
