import bpy, sys
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts'); import u5lib as L
for n,a,b in (('Root | boat',2640,2720),('Ending | ness',2640,2668)):
    o=bpy.data.objects[n]
    print('OBJ',n,'loc',tuple(round(x,4) for x in o.location), 'keys', sorted({int(k.co[0]) for fc in L.fcurves(o) for k in fc.keyframe_points}))
    for f in range(a,b+1):
        bpy.context.scene.frame_set(f)
        print(f,'s',tuple(round(x,6) for x in o.scale),'c',tuple(round(x,4) for x in o.color),'r',tuple(round(x,4) for x in o.rotation_quaternion))
