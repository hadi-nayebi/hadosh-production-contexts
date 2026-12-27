import bpy, sys, json
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit'); import render_preset as RP
json.dump([[a, bool(b), str(c)] for a, b, c in RP.check(bpy.context.scene)], open(sys.argv[sys.argv.index('--') + 1], 'w'))
