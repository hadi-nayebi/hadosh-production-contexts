"""W12 / U5-12: SPEEDBOAT tag grows in place from a 3 % dot (100 % at F417) with the kit's three Unit 1 bounces;
leader stays attached. Run: blender -b -t 1 -Y <Direction-05 copy> -P apply.py   (saves in place)."""
import sys, json, os, bpy
HERE = '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/items/W12'
sys.path.insert(0, HERE)
import tag_grow
O = bpy.data.objects
pr = tag_grow.grow_tag_in_place(O['Tag | speedboat • porcelain'], O['Tag | speedboat • lettering'],
                                O['Tag | speedboat • leader'], P=417, first_visible=401)
pr['tag'] = 'speedboat'
json.dump(pr, open(os.path.join(HERE, 'params.json'), 'w'), indent=1)
bpy.ops.wm.save_mainfile()
print('W12 applied', pr)
