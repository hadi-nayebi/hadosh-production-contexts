import bpy,os,json,time,shutil
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
sc=bpy.context.scene
sc.render.use_sequencer=False
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'; sc.render.image_settings.compression=15
sc.render.use_persistent_data=True
W,H=sc.render.resolution_x,sc.render.resolution_y
PAD,PADB=28,110
objs=[o for o in bpy.data.objects if o.type=='FONT' and any(k in o.name for k in ('| Words |','| First numbers |','| English |','| Numbers |'))]
A,B=int(os.environ['A']),int(os.environ['B']); out=os.environ['OUT']; os.makedirs(out,exist_ok=True)
bfile=os.environ.get('BOXES')
boxes=json.load(open(bfile)) if bfile and os.path.exists(bfile) and os.environ.get('MAKEBOX')!='1' else {}
mk=not boxes
# Frame reuse key = kit/eval_state.frame_signature on the EVALUATED depsgraph (RENDER-STATE-EVAL; Blender 4.3
# API Depsgraph / Object.evaluated_get): sees constraints, drivers, parents, instances and GN, which the old
# action-fcurve hash could not. Frame is already set by the loop, so set_frame=False.
import sys as _sys
_sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
import eval_state as _ES
def state(f):
    return _ES.frame_signature(sc, f, set_frame=False)
log=[]; prev=None; prevf=None; t0=time.time(); nr=0
for f in range(A,B+1):
    sc.frame_set(f)
    if mk:
        xs=[];ys=[]
        dg=bpy.context.evaluated_depsgraph_get()
        for o in objs:
            if o.evaluated_get(dg).hide_render: continue
            for c in o.bound_box:
                p=w2c(sc,sc.camera,o.matrix_world@Vector(c))
                if p.z>0: xs.append(p.x*W); ys.append((1-p.y)*H)
        b=None
        if xs:
            x0=max(0,int(min(xs))-PAD); x1=min(W,int(max(xs))+PAD+1); y0=max(0,int(min(ys))-PAD); y1=min(H,int(max(ys))+PADB+1)
            if x1>x0 and y1>y0: b=[x0,y0,x1,y1]
        boxes[str(f)]=b
    b=boxes[str(f)]
    st=state(f)
    dst=os.path.join(out,'%04d.png'%f)
    if b is None: log.append([f,'nobox']); prev=None; continue
    if os.path.exists(dst) and os.path.getsize(dst)>1000 and os.environ.get('RESUME')=='1':
        log.append([f,'resume']); prev=st; prevf=f; continue
    if st==prev and prevf is not None and boxes[str(prevf)]==b:
        shutil.copyfile(os.path.join(out,'%04d.png'%prevf),dst); log.append([f,'reuse',prevf]); prevf=f; continue
    sc.render.use_border=True; sc.render.use_crop_to_border=False
    sc.render.border_min_x=b[0]/W; sc.render.border_max_x=b[2]/W; sc.render.border_min_y=1-b[3]/H; sc.render.border_max_y=1-b[1]/H
    sc.render.filepath=dst; bpy.ops.render.render(write_still=True); nr+=1
    log.append([f,'render',st]); prev=st; prevf=f
    if mk and bfile and nr%20==0: json.dump(boxes,open(bfile,'w'))
    print('FRAME',f,b,'rendered',nr,round(time.time()-t0,1),flush=True)
if mk and bfile: json.dump(boxes,open(bfile,'w'))
json.dump(log,open(os.path.join(out,'log-%d-%d.json'%(A,B)),'w'))
print('DONE rendered',nr,'of',B-A+1,round(time.time()-t0,1))
