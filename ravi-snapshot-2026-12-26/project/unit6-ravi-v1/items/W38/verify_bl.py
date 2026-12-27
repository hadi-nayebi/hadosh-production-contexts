import sys, json, importlib.util, bpy
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts')
import u6lib as L
D='/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W38/'
sp = importlib.util.spec_from_file_location('w38apply', D+'apply.py')
m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
F0, F1 = 1990, 2060
sig0 = L.all_curves_signature(skip=m.OBJS); d0 = L.dump(m.OBJS, F0, F1)
m.do_apply()
sig1 = L.all_curves_signature(skip=m.OBJS); d1 = L.dump(m.OBJS, F0, F1)
json.dump({'sig_before': sig0, 'sig_after': sig1, 'before': d0, 'after': d1, 'F0': F0, 'peak': m.PEAK}, open(D+'verify_dump.json', 'w'))
print('SIG', sig0 == sig1)
bpy.ops.wm.save_mainfile()
