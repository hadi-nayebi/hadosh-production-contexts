import bpy, sys, mathutils, json
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/kit')
import origin_grid as og
s=bpy.context.scene
def ctr(o):
    pts=[o.matrix_world@mathutils.Vector(c) for c in o.bound_box]; return sum(pts,mathutils.Vector())/8
def axisdir(o):
    m=o.matrix_world; return (m.to_3x3()@mathutils.Vector((1,0,0))).normalized(), m.to_scale()
names=['Distant | hearth','Datum X0','Datum Y0','Axis speed + 0','Axis speed − 0','Axis size + 0','Axis history + 0','Mean • head','Root','Common run']
out={}
for f in [303,330,365,400,486,530,543,694,718,760,800,880,1648,1660,1676,1688,1700,1726,2895,2923,2927,2950,2990,2995]:
    s.frame_set(f); cf=og._cam_frame(s.camera,s); row={}
    for n in names:
        o=s.objects.get(n)
        if not o: continue
        c=ctr(o); d,sc=axisdir(o); p=og._project(c,cf)
        row[n]=dict(c=[round(x,4) for x in c],dir=[round(x,3) for x in d],alpha=round(o.color[3],3),scale=[round(x,4) for x in sc],scr=[round(x,1) for x in p[:2]] if p else None, loc=[round(x,4) for x in o.matrix_world.translation])
    out[f]=row
json.dump(out,open(sys.argv[-1],'w'),indent=1)
print('PROBE OK')
