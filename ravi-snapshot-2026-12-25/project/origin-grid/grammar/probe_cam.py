import bpy, json, sys
sc=bpy.context.scene; cam=sc.camera; out=[]
for f in list(range(1590,1740,2))+list(range(2840,3010,6)):
    sc.frame_set(f); m=cam.matrix_world
    out.append([f,[round(x,3) for x in m.translation],[round(x,3) for x in m.to_euler()], round(cam.data.lens,2)])
json.dump(out,open(sys.argv[-1],'w'))
print('PROBE',len(out))
