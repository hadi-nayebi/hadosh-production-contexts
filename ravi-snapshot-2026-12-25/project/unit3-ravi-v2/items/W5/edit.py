import bpy
D=14
ob=bpy.data.objects
def shift(fc,pred):
    for k in fc.keyframe_points:
        if pred(k.co[0]):
            k.co[0]+=D; k.handle_left[0]+=D; k.handle_right[0]+=D
    fc.update()
for n in ['B033','Flash','Shutter blade','Shutter blade.001']:
    for fc in ob[n].animation_data.action.fcurves: shift(fc,lambda f:True)
for fc in ob['B033 | Photograph'].animation_data.action.fcurves: shift(fc,lambda f:f<3000)
mat=bpy.data.materials['B033 | Photograph']; mat['capture_frame']=2972+D  # texture unchanged: scene static 2944-3000
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//Picture-03-W5.blend'),compress=True)
print('SAVED')
