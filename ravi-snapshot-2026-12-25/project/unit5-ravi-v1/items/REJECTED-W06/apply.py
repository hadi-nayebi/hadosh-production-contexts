# W06 / U5-06: amber accent glow on the arrowheads on "direction." (F222), Unit 2/3 envelope via u5lib.add_glow.
# Run: blender -b -t 1 -Y <copy of Direction-05.blend> -P apply.py [-- peak]
import bpy, sys, json, os
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts'); import u5lib as L
HERE = '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/items/W06'
P = 222
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
PEAK = float(args[0]) if args else json.load(open(os.path.join(HERE, 'glow_params.json')))['peak']
BOATS = ['canoe', 'carrack', 'coracle', 'cutter', 'galleon', 'houseboat', 'hovercraft', 'kayak',
         'longship', 'runabout', 'speedboat', 'trireme', 'yacht']
heads = [bpy.data.objects['Head | ' + b] for b in BOATS]
# idempotence guard: mark objects already glowed
for o in heads:
    if o.get('w06_glow'):
        raise SystemExit('W06 glow already applied to ' + o.name)
for o in heads:
    L.add_glow(o, P, PEAK)
    o['w06_glow'] = PEAK
bpy.ops.wm.save_mainfile()
print('W06 applied peak', PEAK, 'at P', P, 'to', len(heads), 'heads')
