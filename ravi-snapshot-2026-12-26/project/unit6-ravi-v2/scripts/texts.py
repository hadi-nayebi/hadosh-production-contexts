import bpy, sys, json
out = sys.argv[sys.argv.index('--') + 1]
json.dump({c.name: c.body for c in bpy.data.curves if hasattr(c, 'body')}, open(out, 'w'), indent=0, sort_keys=True)
