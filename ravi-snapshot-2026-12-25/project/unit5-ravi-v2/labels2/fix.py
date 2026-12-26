import bpy,sys,os,json
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/kit')
sys.path.insert(0,os.path.join(os.getcwd(),'project'))
import style,labels as L
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
K=float(os.environ.get('K','1.16'))   # 16/13.8
KX={}   # all three measured 13.8 px before (fractional row coverage); one common factor
SPEED_COLOUR=getattr(style,'SPEED',style.TEAL)   # one variable: reserved SPEED axis colour
sc=bpy.context.scene
def lin(h): return L._srgb(h)[:3]
def recolour(o,hexcol):
    rgb=lin(hexcol)
    for fc in o.animation_data.action.fcurves:
        if fc.data_path!='color' or fc.array_index>2: continue
        for k in fc.keyframe_points:
            if k.co.y!=0.0: k.co.y=k.handle_left.y=k.handle_right.y=rgb[fc.array_index]
        fc.update()
def bbox(o,f):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); eo=o.evaluated_get(dg)
    pts=[w2c(sc,sc.camera,eo.matrix_world@Vector(c)) for c in eo.bound_box]
    xs=[p.x*1280 for p in pts]; ys=[(1-p.y)*720 for p in pts]
    return [round(min(xs),1),round(min(ys),1),round(max(xs),1),round(max(ys),1)]
log={'K':K,'speed_colour':SPEED_COLOUR,'align':{}}
for w in ('speed','size','history'):
    log['align'][w]=bpy.data.objects[f'Axis word {w}'].data.align_x
    for n in (f'Axis word {w}',f'Axis pill {w}'):
        o=bpy.data.objects[n]; keyed=False
        for fc in o.animation_data.action.fcurves:
            if fc.data_path=='scale':
                keyed=True
                for k in fc.keyframe_points:
                    kk=K*KX.get(w,1.0); k.co.y*=kk; k.handle_left.y*=kk; k.handle_right.y*=kk
                fc.update()
        if not keyed: o.scale=tuple(v*K*KX.get(w,1.0) for v in o.scale)
        log.setdefault('keyed',{})[n]=keyed
def recolour_all(o,hexcol):
    # every colour key gets the new RGB unless all three channels are 0 at that frame (hidden key);
    # the plain recolour() skips per-channel zeros, which left SPEED's red at teal's 0
    rgb=lin(hexcol); fcs={fc.array_index:fc for fc in o.animation_data.action.fcurves if fc.data_path=='color' and fc.array_index<3}
    frames=sorted({k.co.x for fc in fcs.values() for k in fc.keyframe_points})
    hidden={t for t in frames if all(abs(fcs[i].evaluate(t))<1e-9 for i in fcs)}
    for i,fc in fcs.items():
        for k in fc.keyframe_points:
            if k.co.x not in hidden: k.co.y=k.handle_left.y=k.handle_right.y=rgb[i]
        fc.update()
recolour_all(bpy.data.objects['Axis pill speed'],SPEED_COLOUR)
# pills were created without the renderer's 'flat' flag, so they were shaded and their colour shifted
# (violet rendered blue); flat = unlit exact object colour, like every other label part
for w in ('speed','size','history'):
    pl=bpy.data.objects[f'Axis pill {w}']; pl['flat']=True; pl['bloom']=0.0
names=['Axis word speed','Axis pill speed','Axis pill size','Axis pill history','Tag | speedboat \u2022 rim','Tag | houseboat \u2022 rim']
log['bbox']={f:{n:bbox(bpy.data.objects[n],f) for n in names} for f in (500,530,730,800)}
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('project/Direction-05-Ravi-v2-labels2.blend'))
json.dump(log,open('labels2/fix-log.json','w'),indent=1); print(json.dumps(log))
