"""One Blender session for A04 -> A06 -> A07 (slot job). Each edit is timed and asserted on its own;
the scene is saved only if all three pass. Usage (inside the render-slot flock, -t 2):
  A_SAVE=<out.blend> blender -b <Unit5 v7 base>.blend -t 2 --python run_a04_a06_a07.py
Never overwrite the input: A_SAVE must differ from bpy.data.filepath."""
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
out = os.environ.get('A_SAVE'); assert out, 'set A_SAVE'
assert os.path.abspath(out) != os.path.abspath(bpy.data.filepath), 'refusing to overwrite the input blend'
import a04_u5_head_world_dir as a04, a06_u5_tags_world_anchor as a06, a07_u5_leaders_world_rods as a07
res = {}
for name, mod in (('A04', a04), ('A06', a06), ('A07', a07)):
    t = time.time(); mod.run(); res[name] = round(time.time() - t, 2)
    print(f'{name} PASS in {res[name]} s', flush=True)
t = time.time(); bpy.ops.wm.save_as_mainfile(filepath=out); res['save_s'] = round(time.time() - t, 2)
print('A04-A07 SAVED', out, json.dumps(res))
