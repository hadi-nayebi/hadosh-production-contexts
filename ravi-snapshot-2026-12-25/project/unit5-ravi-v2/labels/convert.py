import bpy,sys,os,json,math
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender')
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/kit')
import style,labels as L
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc=bpy.context.scene
GLASS='Glass \u2022 object emission'
log={}
def lin(h): return L._srgb(h)[:3]
def recolour(o,hexcol):
    """Replace RGB of every colour key (alpha keys untouched); zero-RGB keys stay zero (hidden)."""
    rgb=lin(hexcol)
    for fc in o.animation_data.action.fcurves:
        if fc.data_path!='color' or fc.array_index>2: continue
        for k in fc.keyframe_points:
            if k.co.y!=0.0:
                k.co.y=k.handle_left.y=k.handle_right.y=rgb[fc.array_index]
        fc.update()
def bbox_px(o,f):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); eo=o.evaluated_get(dg)
    pts=[w2c(sc,sc.camera,eo.matrix_world@Vector(c)) for c in eo.bound_box]
    xs=[p.x*1280 for p in pts]; ys=[(1-p.y)*720 for p in pts]
    return [min(xs),min(ys),max(xs),max(ys)]
# --- boat tags: speedboat + houseboat are the pair under discussion -> both focus honey
for boat,hold in (('speedboat',500),('houseboat',530)):
    let=bpy.data.objects[f'Tag | {boat} \u2022 lettering']
    por=bpy.data.objects[f'Tag | {boat} \u2022 porcelain']
    lead=bpy.data.objects[f'Tag | {boat} \u2022 leader']
    bb=bbox_px(por,hold); w_px=bb[2]-bb[0]; h_px=bb[3]-bb[1]
    mesh_w=max(v.co.x for v in por.data.vertices)-min(v.co.x for v in por.data.vertices)
    mesh_h=max(v.co.y for v in por.data.vertices)-min(v.co.y for v in por.data.vertices)
    ppu_x=w_px/(mesh_w*2.3e-5); ppu_y=h_px/(mesh_h*2.3e-5)   # screen px per world unit at hold
    # lettering: lowercase Lora Bold, cap_px=20 (kit convention), ink colour
    let.data.body=boat
    let.data.font=L._font('book')
    let.data.space_character=1.0; let.data.shear=0.0
    let.data.offset_x=0.0; let.data.offset_y=0.003/0.105
    # glyph height per unit scale, measured: Oswald cap 0.59, Lora ascender 0.70 (font units)
    cur_cap_px=0.59*1.012e-3*ppu_y
    mult=(20.0/0.70)/(1.012e-3*ppu_y)
    for fc in let.animation_data.action.fcurves:
        if fc.data_path=='scale':
            for k in fc.keyframe_points:
                k.co.y*=mult; k.handle_left.y*=mult; k.handle_right.y*=mult
            fc.update()
    recolour(let,style.LABEL_INK)
    # card: cream; border = expanded copy behind, focus honey, same keys/alpha
    recolour(por,style.LABEL_CARD)
    rim=por.copy(); rim.data=por.data.copy(); rim.name=f'Tag | {boat} \u2022 rim'
    rim.animation_data.action=por.animation_data.action.copy()
    sc.collection.objects.link(rim)
    bw=3.0  # focus border px
    for v in rim.data.vertices:
        v.co.x*= (w_px+2*bw)/w_px; v.co.y*=(h_px+2*bw)/h_px; v.co.z-=2.0
    recolour(rim,style.FOCUS)
    recolour(lead,style.FOCUS)
    log[boat]=dict(hold=hold,card_px=[round(w_px,1),round(h_px,1)],ppu=[round(ppu_x),round(ppu_y)],
                   old_cap_px=round(cur_cap_px,1),scale_mult=round(mult,4),border_px=bw)
# --- axis words: Oswald CAPITALS 16 px on a pill in the axis colour (kit axis_title proportions,
#     as plain objects with the Glass material + object colour, copying each word's keys)
AXIS={'speed':style.TEAL,'size':style.TEAL,'history':style.INK}  # size/speed teal, history=time navy
for word,hold in (('speed',500),('size',800),('history',800)):
    o=bpy.data.objects[f'Axis word {word}']
    bb=bbox_px(o,hold)
    # screen px per world unit from the word's own scale: Caveat bbox height at scale s
    sc.frame_set(hold)
    s=o.scale.x; h_px=bb[3]-bb[1]
    # measure glyph box of current word in local units via evaluated mesh
    dg=bpy.context.evaluated_depsgraph_get(); me=o.evaluated_get(dg).to_mesh()
    ys=[v.co.y for v in me.vertices]; xs=[v.co.x for v in me.vertices]
    local_h=max(ys)-min(ys)
    ppu=h_px/(local_h*s)
    o.data.body=word.upper(); o.data.font=L._font('label'); o.data.space_character=1.035; o.data.shear=0.0
    o.data.offset_x=0.0; o.data.offset_y=0.025/0.097
    mult=(16.0/0.59)/(s*ppu)
    # scale keys: speed/size/history may have constant scale (no keys) or keyed
    keyed=False
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            if fc.data_path=='scale':
                keyed=True
                for k in fc.keyframe_points:
                    k.co.y*=mult; k.handle_left.y*=mult; k.handle_right.y*=mult
                fc.update()
    if not keyed: o.scale=(o.scale.x*mult,)*3
    recolour(o,style.PAPER)
    # pill behind: kit proportions (ht=1.73*nominal, pad=1.95*nominal) built as rounded plate mesh
    nominal=(16.0/0.59)/ppu          # world cap-nominal
    ht=0.168/0.097*nominal
    dg=bpy.context.evaluated_depsgraph_get(); me=o.evaluated_get(dg).to_mesh()
    xs=[v.co.x for v in me.vertices]; tw=(max(xs)-min(xs))*o.scale.x
    w=tw+1.95*nominal
    r=min(ht*0.235,ht*0.48,w*0.48); pts=[]
    for i,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for j in range(7):
            a=(i+j/6)*math.pi/2; pts.append((sx*(w/2-r)+r*math.cos(a),sy*(ht/2-r)+r*math.sin(a)))
    me2=bpy.data.meshes.new(f'Axis pill {word}')
    me2.from_pydata([(x/(s*mult),y/(s*mult),-0.011/0.097) for x,y in pts],[],[list(range(len(pts)))]); me2.update()
    me2.materials.append(bpy.data.materials[GLASS])
    pill=bpy.data.objects.new(f'Axis pill {word}',me2); sc.collection.objects.link(pill)
    pill.location=o.location; pill.rotation_mode='QUATERNION'; pill.rotation_quaternion=o.rotation_quaternion
    pill.scale=(1,1,1)
    pill.animation_data_create(); pill.animation_data.action=o.animation_data.action.copy()
    # pill keys: keep location/rotation/colour-alpha; colour RGB -> axis colour; scale keys -> 1 (mesh is world-sized)
    for fc in list(pill.animation_data.action.fcurves):
        if fc.data_path=='scale':
            for k in fc.keyframe_points:
                k.co.y*=mult; k.handle_left.y*=mult; k.handle_right.y*=mult
            fc.update()
    recolour(pill,AXIS[word])
    log[word]=dict(hold=hold,ppu=round(ppu),scale_mult=round(mult,4),pill_px=[round(w*ppu,1),round(ht*ppu,1)],colour=AXIS[word])
# pack the Lora font so the scene stays self-contained
for fo in bpy.data.fonts:
    if 'Lora' in fo.name and not fo.packed_file: fo.pack()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('project/Direction-05-Ravi-v2-labels.blend'))
print(json.dumps(log,indent=1))
