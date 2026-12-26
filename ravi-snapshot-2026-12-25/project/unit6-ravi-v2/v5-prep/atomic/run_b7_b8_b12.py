"""Runner: B12 -> B8 -> B7 on the Unit 6 v5 scene; saves only if all three PASS.
blender -b -t 2 Direction-06-Ravi-v5.blend --python run_b7_b8_b12.py   with env B_SAVE=<out.blend>
Refuses to write v4b or the input file unless B_INPLACE=1 (then only Direction-06-Ravi-v5.blend)."""
import os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import b12_u6_house_growth_world as B12, b8_u6_fleet_world as B8, b7_u6_points_world as B7
src = Path(bpy.data.filepath).resolve(); out = os.getenv('B_SAVE', '')
if os.getenv('B_INPLACE') == '1':
    assert src.name == 'Direction-06-Ravi-v5.blend', ('in-place only for v5', src.name); out = str(src)
assert out, 'set B_SAVE=<new .blend> (or B_INPLACE=1 for Direction-06-Ravi-v5.blend)'
out = Path(out).resolve(); assert 'v4b' not in out.name, 'never write v4b'
assert out != src or os.getenv('B_INPLACE') == '1', 'refusing to overwrite the input'
sc = bpy.context.scene; T = {}
for job, mod in (('B12', B12), ('B8', B8), ('B7', B7)):
    t = time.time(); r = mod.apply(sc); assert r['status'] == 'PASS', job; T[job] = round(time.time() - t, 1)
t = time.time(); bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True, relative_remap=False)
print('B7_B8_B12 SAVED', out, 'seconds', T, 'save', round(time.time() - t, 1))
