"""RD-J20 (U3): tether + houseboat leader as live rigs (Copy Location + Stretch To), baked keys removed.
args: -- OUT.blend [--dry]"""
import bpy, sys, json, math
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/fix-u34-apply2/redo')
import rigkit as K
from mathutils import Vector, Matrix
P='/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v3/work/project/opening/'
argv=sys.argv[sys.argv.index('--')+1:]; OUT=argv[0]; DRY='--dry' in argv
R={}
# --- original (pre-fix) tether grow curve, from the delivered v6 scene
bpy.ops.wm.open_mainfile(filepath=P+'Picture-03-Ravi-v6.blend')
t=bpy.data.objects['B035 | Tether']
orig={(c.data_path,c.array_index):[(k.co[0],k.co[1]) for k in c.keyframe_points] for c in t.animation_data.action.fcurves}
R['orig_curves']={f'{a}[{b}]':[len(v),v[0],v[-1]] for (a,b),v in orig.items()}
g=orig[('scale',0)]
R['orig_scale0_keys']=g[:12]
# --- edit scene
bpy.ops.wm.open_mainfile(filepath=P+'Picture-03-Ravi-v8.blend')
O=bpy.data.objects
teth,line,word,pin=O['B035 | Tether'],O['B035 | Copper line'],O['Word | speedboat'],O['Map pin | speedboat']
F=range(2560,4085)
ax=K.long_axis(line)
base={}
for f in F:
    K.setf(f); A,B=K.ends(line,ax); base[f]=(A.copy(),B.copy(),teth.matrix_world.to_scale().x)
# visible frames of the tether (length > 1 mm)
vis=[f for f in F if (base[f][1]-base[f][0]).length>1e-3]
R['tether_visible']=[vis[0],vis[-1]] if vis else None
# grow factor of the baked tether = baked length / live distance anchor->pin-end (gf in fix_u3)
ANCH=Vector((-0.275,0.075,-0.043))
# reference: settled frame after grow, before slide
ref=3000; K.setf(ref)
A0,B0=K.ends(line,ax)
assert (word.matrix_world@ANCH - A0).length<1e-4, ('anchor mismatch',(word.matrix_world@ANCH - A0).length)
# --- rebuild
n=K.strip_fcurves(teth); R['stripped_tether_fcurves']=n
ea=K.new_empty('B035 | Tether anchor', word, word.matrix_world@ANCH)
# target: pin, 0.023 short of it toward the anchor (pin radius gap, as authored), at anchor height
K.setf(ref)
pw=pin.matrix_world.translation.copy(); d=(A0-pw); d.z=0; d.normalize()
eb=K.new_empty('B035 | Tether target', pin, Vector((pw.x+0.023*d.x, pw.y+0.023*d.y, A0.z)))
cz=eb.constraints.new('COPY_LOCATION'); cz.name='Anchor height'; cz.target=ea; cz.use_x=False; cz.use_y=False; cz.use_z=True
# tether: line along local Y (Stretch To axis), length 1 at scale 1
line.location=(0,0.5,0); line.rotation_euler=(-math.pi/2,0,0)
teth.location=(0,0,0); teth.rotation_euler=(0,0,0); teth.scale=(1,1,1)
K.add_stretch(teth, ea, eb, 1.0)
# grow (method fix after v9 run 1: Stretch To REPLACES the owner's Y scale, so a scale-key grow is ignored and the
# line drew full anchor->target length before it should exist). Professional way: the target rides a second
# Copy Location onto the anchor whose INFLUENCE is keyed 1 -> 0 over the original grow keys (constraint
# influence, https://docs.blender.org/manual/en/4.3/animation/constraints/interface/common.html). Length 0 = invisible.
g0,g1=g[0][0],g[1][0]
R['grow_fit']=dict(orig_keys=len(g),start=g0,full_at=g1)
cg=eb.constraints.new('COPY_LOCATION'); cg.name='Grow from anchor'; cg.target=ea
def key_infl(con,pairs,owner):
    for f,v in pairs:
        con.influence=v; owner.keyframe_insert('constraints["%s"].influence'%con.name,frame=f)
    for c in owner.animation_data.action.fcurves:
        if c.data_path=='constraints["%s"].influence'%con.name:
            for k in c.keyframe_points: k.interpolation='BEZIER'; k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
            c.update()
key_infl(cg,((g0,1.0),(g1,0.0)),eb)
# --- houseboat leader: same live rig (X4)
hl=O['Leader thread | houseboat']; hw=O['Word | houseboat']; hp=O['Map pin | houseboat']
hax=K.long_axis(hl); hbase={}
for f in F:
    K.setf(f); a,b=K.ends(hl,hax); hbase[f]=(a.copy(),b.copy(),hl.matrix_world.to_scale().length)
hvis=[f for f in F if hbase[f][2]>1e-3 and (hbase[f][1]-hbase[f][0]).length>1e-4]
R['house_leader_visible']=[hvis[0],hvis[-1]] if hvis else None
K.setf(4084); a,b=K.ends(hl,hax)
# which end is the word end
wa=(a-hw.matrix_world.translation).length; wb=(b-hw.matrix_world.translation).length
R['house_leader_ends_f4084']=dict(a=[round(x,4) for x in a],b=[round(x,4) for x in b],word=[round(x,4) for x in hw.matrix_world.translation],
    pin=[round(x,4) for x in hp.matrix_world.translation],a_to_word=round(wa,4),b_to_word=round(wb,4),
    word_anchor=[round(x,4) for x in hw.matrix_world@ANCH],dist_wordend_to_anchor=round(min((a-hw.matrix_world@ANCH).length,(b-hw.matrix_world@ANCH).length),4))
lp=hl.parent; K.setf(4084)
R['house_leader_parent_scale_f4084']=[round(x,4) for x in lp.matrix_world.to_scale()]
assert abs(lp.matrix_world.to_scale().x-1)<1e-3,'leader parent scale at ref'
wp,pp=(hw,hp) if wa<wb else (hp,hw)
Rr,ha,hb,_=K.rig_line(hl, wp, pp, 4084, 'Leader | houseboat')
# grow: original leader grew with its parent's scale; reproduce as target influence (1 - parent scale) at the parent's keys
pk=[c for c in (lp.animation_data.action.fcurves if lp.animation_data and lp.animation_data.action else []) if c.data_path=='scale' and c.array_index==0]
hg=eb_h=hb
cgh=hb.constraints.new('COPY_LOCATION'); cgh.name='Grow from anchor'; cgh.target=ha
if pk:
    pts=[(k.co[0],1.0-min(1.0,max(0.0,k.co[1]))) for k in pk[0].keyframe_points]
    R['house_grow_keys']=pts[:8]
    key_infl(cgh,pts,hb)
else:
    cgh.influence=0.0; R['house_grow_keys']=None

# --- proof: live result vs baked, every frame
K.setf(2560)
errT=[]; errH=[]
for f in F:
    K.setf(f)
    A,B=K.ends(line,ax); a0,b0,_=base[f]
    L0=(b0-a0).length
    if L0>1e-3: errT.append((max((A-a0).length,(B-b0).length),f))
    elif (B-A).length>1e-3: errT.append(((B-A).length,f))
    a,b=K.ends(hl,hax); A0h,B0h,_=hbase[f]
    if f in hvis: errH.append((max((a-A0h).length,(b-B0h).length),f))
eT=max(errT) if errT else (0,None); eH=max(errH) if errH else (0,None)
R['proof_tether_max_err_u']=[round(eT[0],5),eT[1]]; R['proof_house_max_err_u']=[round(eH[0],5),eH[1]]
for f in (2569,2580,2600,2700,3000,3704,3780,3849,4084):
    K.setf(f); A,B=K.ends(line,ax); a0,b0,_=base[f]
    R.setdefault('tether_samples',{})[f]=dict(len_new=round((B-A).length,4),len_baked=round((b0-a0).length,4),err=round(max((A-a0).length,(B-b0).length),5))
R['tether_keys_now']={f'{c.data_path}[{c.array_index}]':len(c.keyframe_points) for c in teth.animation_data.action.fcurves}
R['constraints']={o.name:[(c.type,c.target.name) for c in o.constraints] for o in (teth,eb,Rr)}
# live-ness proof: line ends on their anchors every visible frame (the rig's job), independent of the old bake
lt=[];lh=[]
for f in F:
    K.setf(f)
    A,B=K.ends(line,ax)
    if (B-A).length>1e-3 and (eb.matrix_world.translation-ea.matrix_world.translation).length>0.2:
        lt.append((max((A-ea.matrix_world.translation).length,(B-eb.matrix_world.translation).length),f))
    if f in hvis and (hb.matrix_world.translation-ha.matrix_world.translation).length>0.05:
        a,b=K.ends(hl,hax)
        lh.append((min(max((a-ha.matrix_world.translation).length,(b-hb.matrix_world.translation).length),max((b-ha.matrix_world.translation).length,(a-hb.matrix_world.translation).length)),f))
R['live_tether_end_err_u']=[round(max(lt)[0],6),max(lt)[1],len(lt)] if lt else None
R['live_house_end_err_u']=[round(max(lh)[0],6),max(lh)[1],len(lh)] if lh else None
assert lt and max(lt)[0]<1e-4, R['live_tether_end_err_u']
assert lh and max(lh)[0]<1e-4, R['live_house_end_err_u']
pre=[]
for f in range(2540,int(g0)+1):
    K.setf(f); A,B=K.ends(line,ax); a,b=K.ends(hl,hax); pre.append(((B-A).length,(b-a).length,f))
R['pre_grow_max_len_tether']=max(pre)[0]; R['pre_grow_len_house_by_frame']={x[2]:round(x[1],4) for x in pre[::4]}
assert max(x[0] for x in pre)<2e-3, ('tether drawn before grow', max(pre))
if not DRY:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True,copy=False); R['saved']=OUT
print('RDRESULT'+json.dumps(R,default=str))
