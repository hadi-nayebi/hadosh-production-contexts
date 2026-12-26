import bpy, sys
out = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.save_as_mainfile(filepath=out, relative_remap=True, compress=True, copy=False)
print("SAVED_AS", out)
