import bpy, sys, math, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/kit')
import style
out=sys.argv[sys.argv.index('--')+1]
sc=bpy.context.scene; cam=sc.camera; F=2700; sc.frame_set(F)
R=style.LABEL_ROLES
FOCUS={'canoe','kayak'}          # narration at this moment: "The canoe and kayak pointed almost the same way"
def srgb2lin(h):
    a=[int(h.strip('#')[i:i+2],16)/255 for i in (0,2,4)]
    return [v/12.92 if v<0.04045 else ((v+0.055)/1.055)**2.4 for v in a]
def setcol(mat,h):
    c=srgb2lin(h)+[1.0]; mat.diffuse_color=c
    for n in mat.node_tree.nodes:
        if n.name in('Body','Bounce','Glow') and 'Color' in n.inputs: n.inputs['Color'].default_value=c
def proj(p): v=w2c(sc,cam,p); return Vector((v.x*1280,(1-v.y)*720))
def ppu_up(o):
    p=o.matrix_world.translation; up=(o.matrix_world.to_3x3()@Vector((0,1,0))).normalized()
    return (proj(p+up*0.1)-proj(p)).length*10
def set_extent(m, W, H):
    """set mesh world width/height about its centre (vertex x,y split by sign)."""
    s=m.matrix_world.to_scale(); me=m.data
    xs=[v.co.x for v in me.vertices]; ys=[v.co.y for v in me.vertices]
    hw=(max(xs)-min(xs))/2; hh=(max(ys)-min(ys))/2
    dw=(W/s.x)/2-hw; dh=(H/s.y)/2-hh
    for v in me.vertices:
        v.co.x+= dw if v.co.x>1e-6 else (-dw if v.co.x<-1e-6 else 0)
        v.co.y+= dh if v.co.y>1e-6 else (-dh if v.co.y<-1e-6 else 0)
    me.update()
lora=bpy.data.fonts['Lora Bold']; osw=bpy.data.fonts['Oswald Bold']
log=[]
REST={'line':(0.371,0.238,0.127),'edge':(0.539,0.371,0.191)}
def remap(m,b,mn):
    """Role remap of keyed colour states: text always dark ink, card always cream; border/arrow keys at the
    rest colour -> CONTEXT, any highlight colour -> FOCUS. Keeps every key time, so the focus switching
    already authored in Unit 3 follows the narration unchanged."""
    ad=m.node_tree.animation_data; fc=[c for c in ad.action.fcurves] if ad and ad.action else []
    by={}
    for c in fc:
        if c.array_index<3:
            for k in c.keyframe_points: by.setdefault((c.data_path,int(round(k.co.x))),[None]*3)[c.array_index]=k.co.y
    states=set(); changed=0
    for c in fc:
        if c.array_index>=3: continue
        for k in c.keyframe_points:
            rgb=by[(c.data_path,int(round(k.co.x)))]
            if mn=='ink': tgt=style.LABEL_INK
            elif mn=='tablet': tgt=style.LABEL_CARD
            else:
                rest=all(v is not None and abs(v-w)<0.02 for v,w in zip(rgb,REST[mn]))
                tgt=style.CONTEXT if rest else style.FOCUS
            states.add((tuple(round(v,3) for v in rgb),tgt))
            k.co.y=srgb2lin(tgt)[c.array_index]; k.handle_left.y=k.co.y; k.handle_right.y=k.co.y; changed+=1
        c.update()
    if not fc:
        setcol(m, dict(ink=style.LABEL_INK,tablet=style.LABEL_CARD).get(mn, style.CONTEXT))
    return dict(mat=m.name,keys=changed,states=sorted(states))
boats=[o.name.split('| ')[1] for o in bpy.data.objects if o.name.startswith('Word | ')]
for b in boats:
    root=bpy.data.objects['Word | '+b]
    root.delta_scale=(1,1,1)                       # undo the 24 px test scaling
    role='focus_boat' if b in FOCUS else 'context_boat'; r=R[role]
    ink=[c for c in root.children if c.type=='FONT'][0]
    gl=bpy.data.objects['Glaze | '+b]; rim=bpy.data.objects['Rim | '+b]
    sc.frame_set(F)
    ppu=ppu_up(ink)
    capw=r['cap_px']/ppu
    ink.data.font=lora; ink.data.body=b.lower(); ink.data.space_character=1.0
    ps=ink.parent.matrix_world.to_scale().x
    s=capw/(0.53*0.903*ink.data.size)/ps
    ink.scale=(s,s,s); ink.delta_scale=(1,1,1)
    bpy.context.view_layer.update()
    iw=ink.evaluated_get(bpy.context.evaluated_depsgraph_get()).dimensions.x*ps
    pad=0.228*capw/0.086; H=0.168*capw/0.086
    W=iw+pad
    bw=r['border_px']/ppu
    set_extent(gl,W,H); set_extent(rim,W+2*bw,H+2*bw)
    for mn in ('ink','tablet','edge','line'):
        m=bpy.data.materials['Map | %s | %s'%(b,mn)]
        log.append(remap(m,b,mn))
    log.append(dict(boat=b,role=role,ppu=round(ppu,1),cap_world=round(capw,4),card_w=round(W,3),border_px=r['border_px']))
# axes: caps, own colours, 24 px
ax=R['axis']
for t,col in (('SIZE',ax['colours']['size']),('EARLIER',ax['colours']['time']),('RECENT',ax['colours']['time'])):
    tag=bpy.data.objects['Tag | '+t]; ink=bpy.data.objects['Ink | '+t]
    tag.delta_scale=(1,1,1); sc.frame_set(F); bpy.context.view_layer.update()
    cur=ink.dimensions.y*ink.parent.matrix_world.to_scale().y*ppu_up(ink)/ (1 if True else 1)
    k=ax['cap_px']/(ink.matrix_world.to_scale().y*0.59*0.82*ppu_up(ink))
    tag.delta_scale=(k,k,k)
    setcol(bpy.data.materials[ [m.name for m in bpy.data.objects[t+' | enamel'].data.materials][0] ], col)
    log.append(dict(axis=t,scale=round(k,3),colour=col))
# axis end word 'smaller' -> caps, axis colour (about the axis)
sm=bpy.data.objects['Ink | smaller']; ppu=ppu_up(sm)
sm.data.font=osw; sm.data.body='SMALLER'; sm.data.space_character=1.035; sm.data.shear=0.0
s=ax['cap_px']/ppu/(0.59*0.82*sm.data.size)/sm.parent.matrix_world.to_scale().x; f=float(__import__('os').environ.get('SMALLER_FIX','1')); sm.delta_scale=(f,f,f)  # its scale is keyed (grow-in), so size via delta_scale, measured from pixels
setcol(sm.material_slots[0].material, ax['colours']['size'])
NUDGE=json.loads(sys.argv[sys.argv.index('--')+2]) if len(sys.argv)>sys.argv.index('--')+2 else {}
import mathutils
for name,(dx,dy) in NUDGE.items():
    o=bpy.data.objects[name]; p=o.matrix_world.translation; a=proj(p)
    px=(proj(p+Vector((0.1,0,0)))-a)*10; py=(proj(p+Vector((0,0.1,0)))-a)*10
    Mx=mathutils.Matrix(((px.x,py.x),(px.y,py.y))); w=Mx.inverted()@Vector((dx,dy))
    P=(o.parent.matrix_world@o.matrix_parent_inverse).inverted().to_3x3() if o.parent else mathutils.Matrix.Identity(3)
    o.delta_location=Vector(o.delta_location)+P@Vector((w.x,w.y,0)); log.append(dict(nudge=name,px=(dx,dy)))
sc.frame_set(F); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
boxes={}
for o in bpy.data.objects:
    if o.type=='MESH' and (o.name.startswith('Rim |') or o.name.endswith('| enamel')) and not o.hide_render:
        oe=o.evaluated_get(dg); pts=[proj(oe.matrix_world@Vector(c)) for c in oe.bound_box]
        bx=(min(p.x for p in pts),min(p.y for p in pts),max(p.x for p in pts),max(p.y for p in pts))
        if bx[2]-bx[0]>3: boxes[o.name]=[round(v) for v in bx]
ks=sorted(boxes); tight=[]
for i,a in enumerate(ks):
    for c in ks[i+1:]:
        A,B=boxes[a],boxes[c]; g=max(B[0]-A[2],A[0]-B[2],B[1]-A[3],A[1]-B[3])
        if g<6: tight.append((a,c,g))
json.dump(dict(log=log,boxes=boxes,tight=tight),open(out+'.json','w'),indent=1)
print('TIGHT',tight)
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
