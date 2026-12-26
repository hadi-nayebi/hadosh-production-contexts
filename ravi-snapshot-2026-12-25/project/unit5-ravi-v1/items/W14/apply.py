"""W14 / U5-14: HOUSEBOAT tag grows in place from a 3 % dot (100 % at F466, 'above') with the kit's three Unit 1 bounces
(settle F485, where the drop begins); leader stays attached. Run: blender -b -t 1 -Y <Direction-05 copy> -P apply.py (saves in place)."""
import sys, json, os, bpy
HERE = '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/items/W14'
sys.path.insert(0, HERE)
import w14_core
pr = w14_core.apply()
json.dump(pr, open(os.path.join(HERE, 'params.json'), 'w'), indent=1)
bpy.ops.wm.save_mainfile()
print('W14 applied', pr)
