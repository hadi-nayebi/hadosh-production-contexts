import bpy,json,re,time
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
T0=time.time()
P='/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/'
sc=bpy.context.scene; log={}
# 1. swap B040
old=bpy.data.images['B040-exposure.png']
new=bpy.data.images.load(P+'photos/B040-exposure-v2.png',check_existing=False); new.pack()
old.user_remap(new); oldname=old.name; bpy.data.images.remove(old); new.name=oldname
log['swap']=dict(image=new.name,size=list(new.size),packed=bool(new.packed_file))
# 2. live arrow crossfade with the print
photo=bpy.data.objects['Memory 02 • speed']
pa=[fc for fc in photo.animation_data.action.fcurves if fc.data_path=='color' and fc.array_index==3][0]
PEAK=0.985; F0,F1=538,706
k={f:max(0.0,1-pa.evaluate(f)/PEAK) for f in range(F0,F1+1)}
boats='canoe kayak longship coracle runabout speedboat galleon yacht hovercraft houseboat carrack trireme cutter'.split()
live=[o for o in bpy.data.objects if re.match(r'(Head|Shaft|Pin|Nucleus|Arrow base \| Head) \| (\w+)$',o.name) and o.name.split(' | ')[-1] in boats]
n_obj=0; added=0
for o in live:
    ad=o.animation_data
    fcs=[fc for fc in ad.action.fcurves if fc.data_path=='color' and fc.array_index==3] if ad and ad.action else []
    if not fcs:
        log.setdefault('no_alpha_curve',[]).append(o.name); continue
    fc=fcs[0]
    orig={f:fc.evaluate(f) for f in range(F0,F1+1)}
    have={round(kp.co.x) for kp in fc.keyframe_points}
    for f in range(F0,F1+1):
        if f not in have: added+=1
        kp=fc.keyframe_points.insert(f,orig[f]*k[f],options={'REPLACE','FAST'})
        kp.interpolation='LINEAR'
    fc.update(); n_obj+=1
log['crossfade']=dict(objects=n_obj,keys_added=added,k_samples={f:round(k[f],3) for f in (538,545,556,640,679,690,706)})
# 4. fit underlines to card outer edges (screen px, measured from B040-exposure-v2 cards incl. 2 px border)
cards={'runabout':(301.4,398.1),'yacht':(913.6,986.4),'galleon':(884.2,967.0),'cutter':(747.0,823.6),'speedboat':(705.1,837.6)}
def bbox(o,f):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); eo=o.evaluated_get(dg)
    pts=[w2c(sc,sc.camera,eo.matrix_world@Vector(c)) for c in eo.bound_box]
    xs=[p.x*1280 for p in pts]; ys=[(1-p.y)*720 for p in pts]; return min(xs),min(ys),max(xs),max(ys)
ul={}
for b,(cx0,cx1) in cards.items():
    o=bpy.data.objects['Print example '+b]
    fcs={fc.array_index:fc for fc in o.animation_data.action.fcurves if fc.data_path=='scale'}
    # peak frame = max scale x
    pk=max(fcs[0].keyframe_points,key=lambda kp:kp.co.y).co.x
    pk=int(round(pk))
    b0=bbox(o,pk)
    # which local axis is screen-x: the one with largest scale-relative extent
    dims=[o.dimensions[i] for i in range(3)]
    ax=max(range(3),key=lambda i:dims[i])
    fac=(cx1-cx0)/(b0[2]-b0[0])
    for kp in fcs[ax].keyframe_points: kp.co.y*=fac; kp.handle_left.y*=fac; kp.handle_right.y*=fac
    fcs[ax].update()
    b1=bbox(o,pk)
    # shift centre: move in world along camera-right by pixel delta
    dpx=((cx0+cx1)/2)-((b1[0]+b1[2])/2)
    if abs(dpx)>0.2:
        cam=sc.camera; right=cam.matrix_world.to_quaternion()@Vector((1,0,0))
        # pixels per world unit along right at object depth
        p0=w2c(sc,cam,o.matrix_world.translation); p1=w2c(sc,cam,o.matrix_world.translation+right*0.001)
        ppu=(p1.x-p0.x)*1280/0.001
        if o.parent is None: o.location+=right*(dpx/ppu)
        else: o.location+=(o.parent.matrix_world.inverted().to_3x3()@right)*(dpx/ppu)
    b2=bbox(o,pk)
    ul[b]=dict(peak=pk,axis=ax,factor=round(fac,4),before=[round(v,1) for v in b0],after=[round(v,1) for v in b2],card=[cx0,cx1])
log['underlines']=ul
log['seconds']=round(time.time()-T0,1)
json.dump(log,open(P+'photo02fix/fix-log.json','w'),indent=1)
print('FIXLOG',json.dumps(log))
bpy.ops.wm.save_as_mainfile(filepath=P+'project/Direction-05-Ravi-v2-labels3.blend',compress=True)
print('SAVED')
