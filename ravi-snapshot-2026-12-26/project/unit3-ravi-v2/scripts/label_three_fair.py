import bpy, sys, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
out=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else None
sc=bpy.context.scene; cam=sc.camera; F=2700; sc.frame_set(F)
PAD=0.228          # Unit 3's own side padding (houseboat glaze 0.767 - ink 0.539)
LORA_H=0.198       # Unit 2 plaque face height for lowercase Lora (Unit 3 caps plaque is 0.168)
def proj(p): v=w2c(sc,cam,p); return Vector((v.x*1280,(1-v.y)*720))
def ppu(o):  # px per world unit at object (x and y on screen)
    p=o.matrix_world.translation; a=proj(p); return (proj(p+Vector((0.1,0,0)))-a)*10, (proj(p+Vector((0,0.1,0)))-a)*10
def widen(mesh_obj, dw, dh):
    me=mesh_obj.data
    for v in me.vertices:
        if v.co.x>1e-6: v.co.x+=dw/2
        elif v.co.x<-1e-6: v.co.x-=dw/2
        if v.co.y>1e-6: v.co.y+=dh/2
        elif v.co.y<-1e-6: v.co.y-=dh/2
    me.update()
notes=[]
# C: fit Lora plaques to the text (Unit 3 padding, Unit 2 height)
dg=bpy.context.evaluated_depsgraph_get()
for n in ['coracle','trireme','speedboat']:
    r=bpy.data.objects['Word | '+n]
    ink=[c for c in r.children if c.type=='FONT'][0]; gl=bpy.data.objects['Glaze | '+n]; rim=bpy.data.objects['Rim | '+n]
    iw=ink.evaluated_get(dg).dimensions.x
    dw=(iw+PAD)-gl.dimensions.x; dh=LORA_H-gl.dimensions.y
    w0,h0=gl.dimensions.x,gl.dimensions.y
    for m in (gl,rim): widen(m,dw,dh)
    notes.append(f"C {n}: plaque {w0:.3f}x{h0:.3f} -> {w0+dw:.3f}x{h0+dh:.3f} (ink {iw:.3f} wide)")
# label nudges in screen px (dx right, dy down); labels only, boats/arrows untouched
SH=json.loads(sys.argv[sys.argv.index('--')+2]) if '--' in sys.argv and len(sys.argv)>sys.argv.index('--')+2 else {}
for name,(dx,dy) in SH.items():
    o=bpy.data.objects[name]; px,py=ppu(o)
    # solve world shift w (x,y) with px*wx + py*wy = (dx,dy)
    import mathutils
    M=mathutils.Matrix(((px.x,py.x),(px.y,py.y))); w=M.inverted()@Vector((dx,dy))
    wv=Vector((w.x,w.y,0))
    P=(o.parent.matrix_world@o.matrix_parent_inverse).inverted().to_3x3() if o.parent else mathutils.Matrix.Identity(3)
    o.delta_location=Vector(o.delta_location)+P@wv
    notes.append(f"nudge {name}: {dx:+d} px x, {dy:+d} px y")
sc.frame_set(F); dg=bpy.context.evaluated_depsgraph_get()
boxes={}
for o in bpy.data.objects:
    if o.type=='MESH' and (o.name.startswith('Rim |') or (o.name.endswith('| enamel'))):
        oe=o.evaluated_get(dg); pts=[proj(oe.matrix_world@Vector(c)) for c in oe.bound_box]
        b=(min(p.x for p in pts),min(p.y for p in pts),max(p.x for p in pts),max(p.y for p in pts))
        if b[2]-b[0]>3: boxes[o.name]=[round(v) for v in b]
for k,b in sorted(boxes.items()): print('BOX',k,b)
ks=sorted(boxes)
for i,a in enumerate(ks):
    for c in ks[i+1:]:
        A,B=boxes[a],boxes[c]
        gx=max(B[0]-A[2],A[0]-B[2]); gy=max(B[1]-A[3],A[1]-B[3])
        if max(gx,gy)<6: print('TIGHT',a,c,'gap',max(gx,gy))
for n in notes: print('NOTE',n)
if out: bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
