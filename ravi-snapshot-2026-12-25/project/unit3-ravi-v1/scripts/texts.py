import bpy, sys, json
json.dump(sorted([o.name + ' = ' + o.data.body for o in bpy.data.objects if o.type == 'FONT']), open(sys.argv[sys.argv.index('--') + 1], 'w'), indent=0)
