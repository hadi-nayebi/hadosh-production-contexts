"""W5 · Unit 3 · Ravi v2: move the photo moment so flash + shutter land on "keep" (orig frame 2990).
Shifts every key of the viewfinder (B033 + its children via parent scale), Flash, both shutter blades,
and the Photograph's two ON keys by D = 2990 - P, where P = frame the blades close (min |y|).
Photograph OFF keys (3055/3067) stay. Idempotent: on an already-shifted scene D = 0 -> no change.
Texture (B033 | Photograph 'Exposure') is NOT re-rendered: nothing else animates in 2944-3000, so the
pre-shutter frame (P-4) looks identical at the new capture frame; only capture_frame metadata is updated.
Usage: blender -b X.blend -P apply.py   (saves in place)"""
import bpy
TARGET=2990
ob=bpy.data.objects
blade=ob['Shutter blade'].animation_data.action.fcurves.find('location',index=1)
P=int(round(min(blade.keyframe_points,key=lambda k:abs(k.co[1])).co[0]))
D=TARGET-P
def shift(fc,keys):
    for k in keys:
        k.co[0]+=D; k.handle_left[0]+=D; k.handle_right[0]+=D
    fc.update()
if D:
    for n in ('B033','Flash','Shutter blade','Shutter blade.001'):
        for fc in ob[n].animation_data.action.fcurves: shift(fc,list(fc.keyframe_points))
    for fc in ob['B033 | Photograph'].animation_data.action.fcurves:
        ks=sorted(fc.keyframe_points,key=lambda k:k.co[0])
        assert len(ks)==4, (fc.data_path,len(ks))
        shift(fc,ks[:2])
        assert ks[1].co[0] < ks[2].co[0], 'photo ON must finish before its OFF'
    m=bpy.data.materials['B033 | Photograph']
    m['capture_frame']=int(m.get('capture_frame',P-4))+D
print('W5_APPLY P',P,'D',D)
bpy.ops.wm.save_mainfile()
