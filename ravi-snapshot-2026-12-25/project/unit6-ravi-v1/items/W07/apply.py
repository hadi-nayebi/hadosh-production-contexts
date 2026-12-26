"""U6-07 (W07): role labels "a home" / "patrol" grow in place from a 3 % dot to exactly 100 % ON their word
("home." F233, "patrol." F278) with the kit's Unit 1 three bounces, using the shared W04 mechanism
(items/W04/label_grow.py). No leaders on these labels. Exit fade F366-397 untouched. Saves the blend it runs on."""
import sys, json, bpy
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W04')
import label_grow as LG
O = bpy.data.objects
INFO = [LG.grow_label(O['Role houseboat'], None, P=233, first_visible=214, bounce=True),
        LG.grow_label(O['Role cutter'], None, P=278, first_visible=262, bounce=True)]
if '--nosave' not in sys.argv:
    bpy.ops.wm.save_mainfile()
json.dump(INFO, open('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W07/apply.json', 'w'), indent=1)
print('APPLY OK', [(i['label'], i['dot_frame'], i['P'], i['contacts']) for i in INFO])
