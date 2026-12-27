import bpy,sys,json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
out=sys.argv[sys.argv.index('--')+1]
s=bpy.context.scene
txt=[o for o in s.objects if o.type=='FONT' and 'LANGUAGE' in o.data.body]
objs=set()
for t in txt:
    objs.add(t); p=t.parent
    while p: objs.add(p); p=p.parent
mesh=[o for o in objs if o.type in ('FONT','MESH')]
res=dict(scene=s.name,frame_start=s.frame_start,frame_end=s.frame_end,camera=s.camera.name if s.camera else None,
 text=[dict(name=t.name,body=t.data.body,hide_render=t.hide_render,hide_viewport=t.hide_viewport,parent=t.parent.name if t.parent else None) for t in txt],
 sign_objs=[dict(name=o.name,type=o.type,hide_render=o.hide_render) for o in objs],
 frames_in_view=[],samples=[],cam_move_frames=0,cam_dist=0.0)
prev=None
for f in range(s.frame_start,s.frame_end+1):
    s.frame_set(f)
    if s.camera:
        loc=tuple(s.camera.matrix_world.translation); rot=tuple(s.camera.matrix_world.to_euler())
        if prev and (max(abs(a-b) for a,b in zip(loc,prev[0]))>1e-5 or max(abs(a-b) for a,b in zip(rot,prev[1]))>1e-5):
            res['cam_move_frames']+=1
            res['cam_dist']+=sum((a-b)**2 for a,b in zip(loc,prev[0]))**.5
        prev=(loc,rot)
    inside=False; best=None; scales=[]
    for o in mesh:
        scales.append(round(max(abs(x) for x in o.matrix_world.to_scale()),4))
        for c in o.bound_box:
            w=o.matrix_world@Vector(c); p=world_to_camera_view(s,s.camera,w)
            if p.z>0 and 0<=p.x<=1 and 0<=p.y<=1 and o.visible_get(): inside=True
            if best is None or p.y<best: best=p.y
    if inside: res['frames_in_view'].append(f)
    if f%200==1 or f==s.frame_end: res['samples'].append([f,round(best,3) if best is not None else None,scales])
# compress ranges
r=[]; 
for f in res['frames_in_view']:
    if r and f==r[-1][1]+1: r[-1][1]=f
    else: r.append([f,f])
res['in_view_ranges']=r; res['in_view_count']=len(res['frames_in_view']); del res['frames_in_view']
json.dump(res,open(out,'w'),indent=1)
print('AUDIT',out,res['text'],res['in_view_ranges'],res['cam_move_frames'])
