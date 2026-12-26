import sys, json, importlib.util, bpy
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts')
import u6lib as L
sp = importlib.util.spec_from_file_location('w41apply', '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W41/apply.py')
m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
F0, F1 = 2240, 2340
sig0 = L.all_curves_signature(skip=m.OBJS); d0 = L.dump(m.OBJS, F0, F1)
m.do_apply()
sig1 = L.all_curves_signature(skip=m.OBJS); d1 = L.dump(m.OBJS, F0, F1)
json.dump({'sig_before': sig0, 'sig_after': sig1, 'before': d0, 'after': d1, 'F0': F0}, open('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W41/verify_dump.json', 'w'))
print('SIG', sig0 == sig1)
