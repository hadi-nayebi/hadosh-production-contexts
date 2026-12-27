"""U6-37 (W37): "house" label grows in place from a 3 % dot to exactly 100 % ON "house." F1921 with the kit's
Unit 1 three bounces, using the shared W04 mechanism (items/W04/label_grow.py). 'Long label' is the label's
leader line (origin = far end near the house-mean point, z-end 7 px short of the word): it stays attached and
fades in with k, like the ID-label leaders. Camera and label are still F1881-2072, so the bounce is the plain one.
Keys only F1915-1941 (guard), leaving room for the U6-38 glow (keys from F2017). Exit F2072-2109 untouched."""
import sys, json, bpy
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W04')
import label_grow as LG
O = bpy.data.objects
INFO = [LG.grow_label(O['House'], O['Long label'], P=1921, first_visible=1912, bounce=True)]   # 1912 (< dot F1913): Cut 16 curves start at F1915, so a hidden key must precede the dot or constant extrapolation shows the dot from F1
if '--nosave' not in sys.argv:
    bpy.ops.wm.save_mainfile()
json.dump(INFO, open('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W37/apply.json', 'w'), indent=1)
print('APPLY OK', [(i['label'], i['dot_frame'], i['P'], i['contacts'], i['guard_frame']) for i in INFO])
