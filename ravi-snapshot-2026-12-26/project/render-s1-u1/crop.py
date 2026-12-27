import bpy,os,json,time,sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
sc=bpy.context.scene
sc.render.use_sequencer=False
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'; sc.render.image_settings.compression=15
sc.render.use_persistent_data=True
W,H=sc.render.resolution_x,sc.render.resolution_y
PAD=int(os.environ.get('PAD','28'))
objs=[o for o in bpy.data.objects if o.type=='FONT' and any(k in o.name for k in ('| Words |','| First numbers |','| English |','| Numbers |'))]
print('OBJS',[o.name for o in objs])
frames=[int(x) for x in os.environ['FR'].split(',')] if 'FR' in os.environ else list(range(int(os.environ['A']),int(os.environ['B'])+1))
out=os.environ['OUT']; os.makedirs(out,exist_ok=True)
full=os.environ.get('FULL')=='1'
boxes={}
t0=time.time()
for i,f in enumerate(frames):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    xs=[];ys=[]
    for o in objs:
        eo=o.evaluated_get(dg)
        if eo.hide_render: continue
        for c in o.bound_box:
            p=w2c(sc,sc.camera,o.matrix_world@Vector(c))
            if p.z<=0: continue
            xs.append(p.x*W); ys.append((1-p.y)*H)
    if not xs: boxes[f]=None; print('FRAME',f,'nobox',flush=True); continue
    x0=max(0,int(min(xs))-PAD); x1=min(W,int(max(xs))+PAD+1); y0=max(0,int(min(ys))-PAD); y1=min(H,int(max(ys))+PAD+1)
    if x1<=x0 or y1<=y0: boxes[f]=None; print('FRAME',f,'offscreen',flush=True); continue
    boxes[f]=[x0,y0,x1,y1]
    if full: sc.render.use_border=False
    else:
        sc.render.use_border=True; sc.render.use_crop_to_border=False
        sc.render.border_min_x=x0/W; sc.render.border_max_x=x1/W
        sc.render.border_min_y=1-y1/H; sc.render.border_max_y=1-y0/H
    sc.render.filepath=os.path.join(out,'%04d.png'%f)
    bpy.ops.render.render(write_still=True)
    print('FRAME',f,i+1,len(frames),boxes[f],round(time.time()-t0,1),flush=True)
json.dump(boxes,open(os.path.join(out,'boxes-%d-%d.json'%(frames[0],frames[-1])),'w'))
