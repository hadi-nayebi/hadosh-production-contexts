import bpy, runpy
runpy.run_path('/home/hatch/workspace/projects/section-zero-blender/tools/examples/tint_boatness_label.py', run_name="__main__")
bpy.ops.wm.save_mainfile(relative_remap=True)
print("EDIT SAVED", bpy.data.filepath)
