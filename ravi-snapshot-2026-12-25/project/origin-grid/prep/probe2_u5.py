import bpy, sys, mathutils, json
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/kit')
import u5geom as g, origin_grid as og
s=bpy.context.scene
def ctr(o): return sum((o.matrix_world@mathutils.Vector(c) for c in o.bound_box),mathutils.Vector())/8
print('W(O)',g.W(g.O),'AX',g.AX,'Lmed',g.median_len(g.O),'Lfar',g.median_len(g.FAR))
s.frame_set(720)
for n,ax in (('Axis size + 3',0),('Axis history + 3',1),('Axis speed + 3',2)):
    o=s.objects[n]; d=(o.matrix_world.to_quaternion()@mathutils.Vector((0,0,1)))
    print('AXCHK',n,round(d.dot(g.AX[ax]),5), 'dist start->line', ((o.matrix_world.translation-g.W(g.O)).cross(g.AX[ax])).length/g.S)
h=s.objects['Distant | hearth']
for f in list(range(1640,1730,4))+list(range(2890,2996,5)):
    s.frame_set(f); p,d=g.fork_from_hearth(s.camera.matrix_world.translation, ctr(h))
    cf=og._cam_frame(s.camera,s); pr=og._project(p,cf)
    print('FORK',f,round(d,4),[round(x,1) for x in pr[:2]], 'hearth scr',[round(x,1) for x in og._project(ctr(h),cf)[:2]], 'edge',round(og.edge_on_angle(p,g.AX[2],cf[0]),1))
plates=[o for o in s.objects if o.get('plate')]
print('PLATES',[o.name for o in plates])
for f in range(500,562,3):
    s.frame_set(f); print('PL',f,[(o.name[:20],round(o.color[3],3)) for o in plates if o.color[3]>0.001], 'shaft canoe', round(s.objects['Shaft | canoe'].color[3],3) if 'Shaft | canoe' in s.objects else None, 'datum',round(s.objects['Datum X1'].color[3],3))
for f in (303,486,718,800,860,880):
    s.frame_set(f); o=s.objects['Axis speed + 1']; st=o.matrix_world.translation
    print('ZAX',f,'alpha',round(o.color[3],3),'dist from O line (local units)',round(((st-g.W(g.O)).cross(g.AX[2])).length/g.S,4))
