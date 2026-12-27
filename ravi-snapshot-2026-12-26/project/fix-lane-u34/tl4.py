import bpy
s=bpy.context.scene;O=bpy.data.objects
sh=[o for o in O if o.name.startswith('Shaft | ')]
g=O['B037 | Parallel to size']; pm=O['Principal measure']
for f in list(range(480,560,4))+list(range(1300,1340,4))+list(range(1760,1963,6)):
    s.frame_set(f)
    vis=sum(1 for o in sh if o.matrix_world.to_scale().length>1e-3 and not o.hide_render)
    c=s.camera.matrix_world.translation
    print("TL",f,"shafts",vis,"/",len(sh),"grid sc %.3f a %.2f"%(g.matrix_world.to_scale().length,g.color[3]),"pm a %.2f"%pm.color[3],"spd %.2f"%O['B036 | Speed axis'].matrix_world.to_scale()[0],"cam",[round(v,2) for v in c])
