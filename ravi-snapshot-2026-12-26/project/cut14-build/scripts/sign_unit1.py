"""Cut 14 · LANGUAGE MODELS sign never leaves (Hadi, Dec 22, 2026).
Removes the sign's exit (scale 1 -> 0 at frames 1123-1136) from Unit 1 FINAL; nothing else changes."""
import bpy, sys, json, time
t0=time.time()
o=bpy.data.objects['B007 | On the back bench']
act=o.animation_data.action
before={ (fc.data_path,fc.array_index):[tuple(k.co) for k in fc.keyframe_points] for a in bpy.data.actions for fc in a.fcurves}
removed=0
for fc in act.fcurves:
    if fc.data_path=='scale':
        for k in list(fc.keyframe_points):
            if k.co.x>1006.5 and k.co.y<0.5:
                fc.keyframe_points.remove(k); removed+=1
        for k in fc.keyframe_points:
            if k.co.x>=1006: k.interpolation='CONSTANT'
        fc.update()
s=bpy.context.scene
vals=[]
for f in [1006,1123,1136,1200,1356]:
    s.frame_set(f); vals.append((f,tuple(round(v,4) for v in o.scale)))
assert removed==3 and all(v[1]==(1.0,1.0,1.0) for v in vals), vals
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
print('SIGN_EDIT',removed,vals,round(time.time()-t0,3))
