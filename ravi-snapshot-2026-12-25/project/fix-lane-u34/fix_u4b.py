"""FA-J28 v2: stronger/wider speedboat card lift in Picture-04-Ravi-v6.blend (in place on v6).
Replaces the v1 bump (f24-260, z+0.11) with f10-300 plateau bump z+0.30 x+0.06. Asserts; no render."""
import bpy, json, math
s=bpy.context.scene; O=bpy.data.objects
word=O['Word | speedboat']
def bump(f,a,b):
    if f<=a or f>=b: return 0.0
    u=(f-a)/(b-a); return math.sin(math.pi*u)**2
def bump2(f,a=10,b=300):
    if f<=a or f>=b: return 0.0
    u=(f-a)/(b-a)
    return min(1.0, math.sin(math.pi*u)**0.5)
for idx,amp1,amp2 in ((2,0.11,0.30),(0,0.04,0.06)):
    c=word.animation_data.action.fcurves.find('delta_location',index=idx)
    assert c,idx
    for p in c.keyframe_points:
        d=amp2*bump2(p.co[0])-amp1*bump(p.co[0],24,260)
        p.co[1]+=d; p.handle_left[1]+=d; p.handle_right[1]+=d
    c.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True,copy=False)
print('RESULT{"J28v2":"lift z+0.30 x+0.06 plateau f10-300"}')
