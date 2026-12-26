import bpy,os
import sys; sys.path.insert(0,"/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/project")
s=bpy.context.scene
for old_name,new_path in [x.split('=') for x in os.environ['SWAP'].split(',') if x]:
    old=bpy.data.images[old_name]
    new=bpy.data.images.load(new_path,check_existing=False); new.pack()
    old.user_remap(new); print('SWAPPED',old_name,'->',new_path,new.size[:])
exec(compile(open('/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/project/export.py').read(),'export.py','exec'))
