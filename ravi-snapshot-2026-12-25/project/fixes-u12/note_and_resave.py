import bpy, sys
sc=bpy.context.scene
sc['fixes_dec24']='FA-J23 merged Fraunces desk words + FA-J27 ENGLISH/NUMBERS offset->bevel'+(' + FA-J22 B016 exit f1681->1697' if 'Picture-02' in bpy.data.filepath else '')
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, relative_remap=True, compress=True)
print('RESAVED', bpy.data.filepath)
