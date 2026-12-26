import bpy,sys,os,json,re,time
T0=time.time()
P='/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/'
sys.path.insert(0,P+'project')
sc=bpy.context.scene; log={}
GHOST=os.environ.get('GHOST','hide')
# 1. swap B033
old=bpy.data.images['B033-exposure.png']
new=bpy.data.images.load(P+'photos/B033-exposure-v2.png',check_existing=False); new.pack()
old.user_remap(new); oldname=old.name; bpy.data.images.remove(old); new.name=oldname
log['swap']=dict(image=new.name,size=list(new.size),packed=bool(new.packed_file))
# 2. ghost heads in photo-01 window
photo=bpy.data.objects['Memory 01 • the tray']
pa=[fc for fc in photo.animation_data.action.fcurves if fc.data_path=='color' and fc.array_index==3][0]
F0,F1=9,303
peak=max(pa.evaluate(f) for f in range(F0,F1+1))
boats='canoe kayak longship coracle runabout speedboat galleon yacht hovercraft houseboat carrack trireme cutter'.split()
live=[o for o in bpy.data.objects if re.match(r'(Head|Shaft|Pin|Nucleus|Arrow base \| Head) \| (\w+)$',o.name) and o.name.split(' | ')[-1] in boats]
def afc(o):
    if o.animation_data and o.animation_data.action:
        x=[fc for fc in o.animation_data.action.fcurves if fc.data_path=='color' and fc.array_index==3]
        return x[0] if x else None
live_max_hold=max((afc(o).evaluate(f) if afc(o) else o.color[3]) for o in live for f in range(185,273))
log['photo01']=dict(peak_alpha=round(peak,4),alpha={f:round(pa.evaluate(f),4) for f in (9,30,150,220,260,280,290,300,303,310)},live_objects=len(live),live_alpha_max_185_272=round(live_max_hold,4),decision=GHOST)
if GHOST=='hide':
    k={f:max(0.0,1-pa.evaluate(f)/peak) for f in range(F0,F1+1)}
    n_obj=0; added=0
    for o in live:
        fc=afc(o)
        if not fc:
            log.setdefault('no_alpha_curve',[]).append(o.name); continue
        orig={f:fc.evaluate(f) for f in range(F0,F1+1)}
        have={round(kp.co.x) for kp in fc.keyframe_points}
        for f in range(F0,F1+1):
            if f not in have: added+=1
            kp=fc.keyframe_points.insert(f,orig[f]*k[f],options={'REPLACE','FAST'})
            kp.interpolation='LINEAR'
        fc.update(); n_obj+=1
    log['crossfade']=dict(objects=n_obj,keys_added=added,k_samples={f:round(k[f],3) for f in (9,150,220,260,280,290,300,303)})
# 3. underlines -> honey #B16D19 (linear), colour values only, all RGB keys
def lin(h):
    a=[int(h[i:i+2],16)/255.0 for i in (0,2,4)]
    return [v/12.92 if v<0.04045 else ((v+0.055)/1.055)**2.4 for v in a]
honey=lin('B16D19'); ul={}
for b in ('runabout','yacht','galleon','cutter','speedboat'):
    o=bpy.data.objects['Print example '+b]; changed=0; before={}
    for fc in o.animation_data.action.fcurves:
        if fc.data_path!='color' or fc.array_index>2: continue
        vals=sorted({round(kp.co.y,4) for kp in fc.keyframe_points})
        before[fc.array_index]=vals
        for kp in fc.keyframe_points:
            if abs(kp.co.y-honey[fc.array_index])>1e-9: changed+=1
            kp.co.y=kp.handle_left.y=kp.handle_right.y=honey[fc.array_index]
        fc.update()
    # base colour too (evaluated colour comes from keys, but keep consistent)
    o.color=(honey[0],honey[1],honey[2],o.color[3])
    ul[b]=dict(keys_changed=changed,before=before,after=[round(x,6) for x in honey])
log['underlines_honey']=ul
log['seconds']=round(time.time()-T0,1)
json.dump(log,open(P+'finalprep/fix-log.json','w'),indent=1)
print('FIXLOG',json.dumps(log))
bpy.ops.wm.save_as_mainfile(filepath=P+'project/Direction-05-Ravi-v2-labels4.blend',compress=True)
print('SAVED labels4')
# after proofs
import light
os.makedirs(P+'finalprep/after',exist_ok=True)
r=light.Renderer(sc)
for f in (150,220,260,290,640):
    sc.frame_set(f); open(f'{P}finalprep/after/f{f}.rgb','wb').write(r.render()); print('wrote after',f)
r.close()
