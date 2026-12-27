"""U6-04 (W04): ID labels "houseboat"/"cutter" grow in place from a 3 % dot to 100 % ON their word
("houseboat" F62, "cutter" F81) with the kit's Unit 1 three bounces; leaders stay attached and fade in with k.
Exit (fade F388-436) untouched. Saves the blend it runs on."""
import sys, json, bpy
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W04')
import label_grow as LG
O = bpy.data.objects
INFO = [LG.grow_label(O['ID houseboat'], O['ID houseboat • leader'], P=62, first_visible=50, bounce=True),
        LG.grow_label(O['ID cutter'], O['ID cutter • leader'], P=81, first_visible=68, bounce=True)]
if '--nosave' not in sys.argv:
    bpy.ops.wm.save_mainfile()
json.dump(INFO, open('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W04/apply.json', 'w'), indent=1)
print('APPLY OK', [(i['label'], i['dot_frame'], i['P'], i['contacts']) for i in INFO])
